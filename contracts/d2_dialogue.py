"""Internal D2 turn contracts; no transport or legacy memory."""

from dataclasses import dataclass
from typing import Literal, Protocol, Self

from pydantic import Field, model_validator

from contracts.d2_session_context import (
    D2SessionState, D2SessionActivity, D2SessionContextProjection,
)
from contracts.d2_tenant_snapshot import D2ModelView
from contracts.d2_dialogue_result import D2ExplanationTask, D2ParsedDialogueResult
from contracts.response_plan import ResponsePlanModel
from contracts.lead_consent import LeadConsentReceipt
from contracts.response_plan_materialization import D2SelectedDocumentAction, MaterializedResponseOutcome
from contracts.response_plan_session import D2SelectedUiRef
from contracts.response_plan_session import D2DialogueReceiptRef


class D2EntryPageContext(ResponsePlanModel):
    path: str
    topic_id: str


class D2DialogueRecord(ResponsePlanModel):
    entry_page_context: D2EntryPageContext | None = None
    state: D2SessionState
    activity: D2SessionActivity
    tenant_fingerprint: str

    @model_validator(mode="after")
    def _same_session(self) -> Self:
        if self.state.session_key != self.activity.session_key:
            raise ValueError("d2_activity_owner_mismatch")
        if not self.tenant_fingerprint:
            raise ValueError("d2_tenant_fingerprint_required")
        return self


D2LeadEffectStatus = Literal["not_requested", "pending", "sent", "failed", "unknown", "demo_stub"]


class D2LeadEffect(ResponsePlanModel):
    """PII-free receipt for an already-authorized existing lead-flow effect."""

    effect_id: str | None = None
    status: D2LeadEffectStatus = "not_requested"

    @model_validator(mode="after")
    def _validate_shape(self) -> Self:
        if self.status == "not_requested":
            if self.effect_id is not None:
                raise ValueError("d2_lead_effect_id_without_effect")
        elif not self.effect_id or not self.effect_id.strip():
            raise ValueError("d2_lead_effect_id_required")
        return self


@dataclass(frozen=True)
class D2ProviderInput:
    user_message: str
    model_view: D2ModelView
    context: D2SessionContextProjection
    entry_page_context: D2EntryPageContext | None = None
    selected_ui_ref: D2SelectedUiRef | None = None
    selected_document_action: D2SelectedDocumentAction | None = None
    known_task: D2ExplanationTask | None = None


@dataclass(frozen=True)
class D2PriceToolReply:
    """One turn's native tool transcript; never persisted as dialogue memory."""

    result: D2ParsedDialogueResult
    messages: tuple[dict, ...]
    tool_calls: tuple[dict, ...]


class D2RawProvider(Protocol):
    def generate(self, request: D2ProviderInput) -> str | D2PriceToolReply | D2ParsedDialogueResult:
        """Return ordinary text or native price requests, without an envelope adapter."""
        ...

    def complete_price(self, reply: D2PriceToolReply, outcome: dict) -> str:
        """Finish prose using the already frozen price result, without more tools."""
        ...


class D2LeadEffectDispatcher(Protocol):
    """One-shot bridge to the existing lead flow; it never receives model input."""

    def dispatch(self, *, effect_id: str) -> D2LeadEffectStatus:
        """Return a terminal status, without automatic retry semantics."""
        ...


class D2CompletedTurn(ResponsePlanModel):
    """Durable final result for exactly one client/session/request triple."""

    request_id: str
    request_fingerprint: str
    response: MaterializedResponseOutcome
    context: D2SessionContextProjection
    committed_revision: int
    lead_effect: D2LeadEffect = D2LeadEffect()
    consent_receipt: LeadConsentReceipt | None = None
    lead_consent_request_id: str | None = None
    dialogue_ref: D2DialogueReceiptRef | None = None
    open_catalog: bool = Field(default=False, exclude_if=lambda value: not value)
    catalog_version: str | None = None

    @model_validator(mode="after")
    def _validate_identity(self) -> Self:
        if not self.request_id.strip():
            raise ValueError("d2_request_id_required")
        if not self.request_fingerprint.strip():
            raise ValueError("d2_request_fingerprint_required")
        if self.dialogue_ref is not None and self.dialogue_ref.request_id != self.request_id:
            raise ValueError('d2_dialogue_ref_owner_mismatch')
        if self.committed_revision < 1:
            raise ValueError("d2_committed_revision_invalid")
        if self.consent_receipt is not None:
            key = self.response.resolved.session_delta.session_key
            if (self.consent_receipt.client_id != key.client_id or self.consent_receipt.sid != key.sid
                    or self.consent_receipt.request_id != self.request_id):
                raise ValueError("lead_consent_receipt_owner_mismatch")
        return self


@dataclass(frozen=True)
class D2DialogueTurn:
    response: MaterializedResponseOutcome
    context: D2SessionContextProjection
    committed_revision: int
    request_id: str
    idempotent_replay: bool = False
    lead_effect: D2LeadEffect = D2LeadEffect()
    catalog_version: str | None = None
    open_catalog: bool = False
