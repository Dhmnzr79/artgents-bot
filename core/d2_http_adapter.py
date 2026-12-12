"""JSON transport for the single durable D2 dialogue turn."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from contracts.response_plan import SessionKey
from core import d2_diagnostics as diagnostics
from core.d2_full_audit import full_audit, full_audit_enabled, full_audit_exception
from core.d2_storage import dialogue_store_path
from core.d2_admin_metrics import observe_request
from core.d2_dialogue import run_d2_dialogue_turn
from core.d2_dialogue_store import D2DialogueStore, D2RequestIdConflict, D2RequestInProgress
from core.d2_live_provider import D2HttpProvider
from core.d2_demo_limits import reserve_demo_call, DEMO_CLIENTS
from core.d2_usage_limits import ClientUsageAdmission, load_usage_limits, visitor_bucket
from core.d2_tenant_snapshot import d2_clients_root
from session import (
    bind_session_client, capture_lead_session_row, restore_lead_session_row, sid_from_body,
)


# Set only by the loopback launcher, never by a request or client configuration.
local_demo_provider = None


def _response_payload(turn, *, session_key: SessionKey) -> dict:
    # The D2 completion already contains the final text and projected UI.
    # Do not reselect, re-render, or run legacy finalization here.
    ui = turn.response.ui_projection.model_dump(mode="json")
    if session_key.client_id == "demo" and turn.open_catalog:
        ui["open_catalog"] = True
    return {
        "answer": turn.response.rendered_text,
        "attribution_kind": turn.response.resolved.attribution_kind,
        "sid": session_key.sid,
        "client_id": session_key.client_id,
        "request_id": turn.request_id,
        "ui": ui,
        "actions": {
            "quick_replies": ui["quick_replies"],
            "buttons": ui["buttons"],
            "widget": ui["widget"],
            "video": ui["video"],
        },
        "revision": turn.committed_revision,
        "catalog_version": turn.catalog_version,
        "lead_effect": turn.lead_effect.model_dump(mode="json"),
    }


def _audit_lead_after(sid: str, *, phase: str) -> None:
    # This extra read exists only for the local full transcript. A failed
    # audit read must never turn a committed answer into a failed turn.
    if not full_audit_enabled():
        return
    try:
        full_audit("lead_session_after", phase=phase, row=capture_lead_session_row(sid))
    except Exception as exc:
        full_audit_exception("lead_session_after", exc)


def run_d2_ask_json(data: dict, *, client_id: str, peer_ip: str | None = None) -> dict:
    diagnostics.stage("request")
    supported = {"client_id", "sid", "request_id", "q", "ref", "ui_revision", "visitor_id", "entry_page_path"}
    if set(data) - supported:
        raise ValueError("d2_unsupported_request_fields")
    for name in ("sid", "ref"):
        if name in data and data[name] is not None and not isinstance(data[name], str):
            raise ValueError("d2_request_field_invalid")
    if 'entry_page_path' in data:
        from contracts.widget_config import WidgetPageMenuV1
        path_value = data['entry_page_path']
        if not isinstance(path_value,str) or len(path_value)>512:
            raise ValueError('entry_page_path_invalid')
        WidgetPageMenuV1._exact_paths([path_value])
    if data.get("ref") is not None and not data["ref"].strip():
        raise ValueError("d2_stale_or_unsupported_ref")
    if data.get("ref"):
        if type(data.get("ui_revision")) is not int or data["ui_revision"] < 1:
            raise ValueError("d2_ui_revision_required")
        if data.get("q"):
            raise ValueError("d2_ui_action_requires_empty_question")
    elif "ui_revision" in data:
        raise ValueError("d2_ui_revision_without_action")
    sid = sid_from_body(data)
    request_id = data.get("request_id")
    if request_id is None:
        request_id = uuid.uuid4().hex
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("d2_request_id_required")
    user_message = data.get("q") or ""
    if not isinstance(user_message, str):
        raise ValueError("d2_question_invalid")
    limits = load_usage_limits(client_id, clients_root=d2_clients_root())
    visitor_bucket(data.get("visitor_id"), peer_ip)
    if limits and len(user_message) > limits.message_max_chars:
        raise ValueError("message_too_long")
    key = SessionKey(client_id=client_id, sid=sid)
    full_audit(
        "validated_request", client_id=client_id, sid=sid,
        request_id=request_id, user_message=user_message,
        selected_ref=data.get("ref"), ui_revision=data.get("ui_revision"),
    )
    bind_session_client(client_id)
    path = dialogue_store_path(client_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    diagnostics.stage("store_open")
    with observe_request(client_id, sid, request_id) as observation, D2DialogueStore(path) as store:
        usage = ClientUsageAdmission(store._connection, limits=limits, client_id=client_id,
            sid=sid, request_id=request_id, visitor_id=data.get("visitor_id"), peer_ip=peer_ip) if limits else None
        lead_before = capture_lead_session_row(sid)
        full_audit("lead_session_before", row=lead_before)
        try:
            factory = local_demo_provider if client_id == "demo" and local_demo_provider else D2HttpProvider
            turn = run_d2_dialogue_turn(
                session_key=key,
                user_message=user_message,
                provider=factory(admission=lambda: reserve_demo_call(
                    sid=sid, request_id=request_id, visitor_id=data.get("visitor_id"),
                    peer_ip=peer_ip, client_id=client_id,
                )) if client_id in DEMO_CLIENTS else D2HttpProvider(admission=usage.model if usage else None),
                clients_root=d2_clients_root(),
                store=store,
                now=datetime.now(timezone.utc),
                request_id=request_id,
                lead_ui_ref=data.get("ref"),
                ui_revision=data.get("ui_revision"),
                lead_bridge=True,
                usage_admission=usage,
                entry_page_path=data.get('entry_page_path'),
            )
        except (D2RequestIdConflict, D2RequestInProgress) as exc:
            diagnostics.failure(exc)
            full_audit_exception("adapter_conflict", exc)
            _audit_lead_after(sid, phase="conflict")
            raise
        except Exception as exc:
            diagnostics.failure(exc)
            full_audit_exception("adapter_turn", exc)
            diagnostics.stage("rollback")
            completed = store._connection.execute(
                "SELECT 1 FROM d2_turn_request WHERE client_id=? AND sid=? "
                "AND request_id=? AND status='complete'",
                (client_id, sid, request_id),
            ).fetchone()
            if completed is None:
                diagnostics.completion_not_found()
                full_audit("rollback_decision", completion_found=False, restore_lead=True)
                restore_lead_session_row(sid, lead_before)
                full_audit("rollback_result", lead_row_restored=True)
                _audit_lead_after(sid, phase="rollback")
            else:
                diagnostics.committed()
                full_audit("rollback_decision", completion_found=True, restore_lead=False)
                _audit_lead_after(sid, phase="committed_error")
            raise
        _audit_lead_after(sid, phase="success")
        observation.complete(turn.idempotent_replay)
        diagnostics.stage("store_close")
    diagnostics.stage("payload")
    payload = _response_payload(turn, session_key=key)
    full_audit("adapter_result", payload=payload, idempotent_replay=turn.idempotent_replay)
    return payload
