"""CP5-M1: D2 commercial data contract is loaded through the tenant snapshot."""

from __future__ import annotations

import json
import os
import shutil
import socket
import sqlite3
from pathlib import Path

import pytest
import yaml

from core.d2_tenant_snapshot import D2TenantSnapshotError, build_d2_model_view, load_d2_tenant_snapshot


def _copy_named(tmp_path: Path, name: str) -> Path:
    root = tmp_path / "clients"
    shutil.copytree(Path("clients") / "demo", root / name)
    return root


def _commercial_path(root: Path, name: str = "demo") -> Path:
    return root / name / "target_response" / "d2_commercial.json"


def _read_commercial(root: Path, name: str = "demo") -> dict[str, object]:
    return json.loads(_commercial_path(root, name).read_text(encoding="utf-8"))


def _write_commercial(root: Path, payload: dict[str, object], name: str = "demo") -> None:
    _commercial_path(root, name).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _load(root: Path, name: str = "demo"):
    return build_d2_model_view(load_d2_tenant_snapshot(name, clients_root=root))


@pytest.fixture(autouse=True)
def isolated_io(monkeypatch, tmp_path):
    log_dir = tmp_path / "logs"
    log_dir.mkdir()
    monkeypatch.setenv("BOT_LOG_DIR", str(log_dir))
    os.environ["BOT_LOG_DIR"] = str(log_dir)

    def forbidden(*_args, **_kwargs):
        raise AssertionError("network forbidden in CP5-M1")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(socket.socket, "connect_ex", forbidden)
    monkeypatch.setattr(socket.socket, "sendto", forbidden)
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    connect = sqlite3.connect

    def isolated_connect(database, *args, **kwargs):
        assert Path(database).resolve().is_relative_to(tmp_path.resolve()), "non-test DB forbidden"
        return connect(database, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", isolated_connect)


def test_demo_pack_loads_commercial_contract_through_snapshot(tmp_path: Path) -> None:
    root = _copy_named(tmp_path, "demo")
    view = _load(root)
    commercial = view.commercial
    classic = next(item for item in commercial.service_profiles if item.service_id == "classic")
    assert view.client_id == "demo"
    assert not hasattr(commercial, "promo_facts")
    assert not hasattr(classic, "promo_refs")
    assert classic.price_detail_ids == ("includes", "stages")
    assert classic.price_booster_id is None and classic.also_list_id is None
    assert commercial.service_profiles == (classic,)
    assert commercial.price_booster_packages == commercial.also_list_packages == ()
    assert commercial.incompatibility_groups[0].explanation_text


def _with_packages(payload):
    # Exercise optional packages independently of the Demo editorial policy.
    payload["price_booster_packages"] = [
        {"package_id": "work", "name": "Условия", "body_text": "Проверка условий."}
    ]
    payload["also_list_packages"] = [
        {"package_id": "docs", "name": "Документы", "body_text": "Проверка документов."}
    ]
    payload["service_profiles"][0].update(price_booster_id="work", also_list_id="docs")


def test_empty_and_missing_packages_are_valid(tmp_path: Path) -> None:
    root = _copy_named(tmp_path, "demo")
    payload = _read_commercial(root)
    payload["price_booster_packages"] = []
    payload["also_list_packages"] = []
    payload["service_profiles"] = [{"service_id": "caries"}]
    _write_commercial(root, payload)
    view = _load(root)
    assert view.commercial.price_booster_packages == ()
    assert view.commercial.also_list_packages == ()
    assert view.commercial.service_profiles[0].price_booster_id is None

    _commercial_path(root).unlink()
    missing = _load(root)
    assert missing.commercial.service_profiles == ()
    assert not hasattr(missing.commercial, "promo_facts")


def test_fact_only_edit_supplies_both_forms_from_captured_snapshot(tmp_path: Path, monkeypatch) -> None:
    from contracts.response_plan import SessionKey
    from core.d2_snapshot_sources import build_d2_snapshot_sources

    root = _copy_named(tmp_path, "demo")
    path = root / "demo" / "target_response" / "pricebook" / "facts.json"
    facts = json.loads(path.read_text(encoding="utf-8"))
    fact = facts["implant_same_day_discount"]
    fact["microfact_text"] = "Проверочная короткая форма: до 15%."
    fact["text_fact"] = "Проверочная полная форма: до 15% при оплате в день обращения."
    path.write_text(json.dumps(facts, ensure_ascii=False), encoding="utf-8")
    snapshot = load_d2_tenant_snapshot("demo", clients_root=root)
    view = build_d2_model_view(snapshot)
    # Later disk edits cannot replace the already captured authority.
    fact["text_fact"] = "Не должна попасть в захваченный ответ."
    path.write_text(json.dumps(facts, ensure_ascii=False), encoding="utf-8")

    def forbidden(*_args, **_kwargs):
        raise AssertionError("filesystem read after snapshot capture")

    monkeypatch.setattr(Path, "read_text", forbidden)
    monkeypatch.setattr(Path, "read_bytes", forbidden)
    sources = build_d2_snapshot_sources(
        snapshot, model_view=view, operations=(), session_key=SessionKey(client_id="demo", sid="kb1"),
    )
    assert set(sources.material_authority.bundle.facts) == set(snapshot.bundle.facts)
    fact = sources.material_authority.bundle.facts["implant_same_day_discount"]
    assert fact.microfact_text == "Проверочная короткая форма: до 15%."
    assert fact.text_fact == "Проверочная полная форма: до 15% при оплате в день обращения."
    assert not hasattr(sources.d2_commercial, "promo_facts")


@pytest.mark.parametrize("field", ["short_text", "full_text"])
def test_promo_reference_rejects_legacy_text_fields(tmp_path: Path, field: str) -> None:
    root = _copy_named(tmp_path, "demo")
    payload = _read_commercial(root)
    payload["promo_facts"] = [{"fact_id": "implant_same_day_discount"}]
    payload["promo_facts"][0][field] = "Второй источник текста запрещён."
    _write_commercial(root, payload)
    with pytest.raises(D2TenantSnapshotError, match="commercial_config_invalid"):
        _load(root)


@pytest.mark.parametrize(
    ("fault", "code"),
    (
        ("unknown_fact", "commercial_config_invalid"),
        ("foreign_tenant", "commercial_tenant_mismatch"),
        ("two_boosters", "commercial_package_not_single"),
        ("two_also", "commercial_package_not_single"),
        ("legacy_forms", "commercial_config_invalid"),
        ("promo_cap", "commercial_config_invalid"),
        ("inapplicable", "commercial_config_invalid"),
        ("unknown_package", "commercial_package_unavailable"),
        ("unknown_service", "commercial_service_unavailable"),
        ("unknown_group_id", "commercial_incompatibility_ref_unavailable"),
        ("meaning_duplicate", "commercial_meaning_duplicate"),
    ),
)
def test_broken_commercial_contract_fails_closed(tmp_path: Path, fault: str, code: str) -> None:
    root = _copy_named(tmp_path, "demo")
    payload = _read_commercial(root)
    classic = next(item for item in payload["service_profiles"] if item["service_id"] == "classic")
    if fault == "unknown_fact":
        payload["promo_facts"] = [{"fact_id": "missing_promo"}]
        classic["promo_refs"] = ["missing_promo", "free_implant_consult"]
    elif fault == "foreign_tenant":
        payload["client_id"] = "clinic_b"
    elif fault == "two_boosters":
        classic["price_booster_id"] = ["implant_work_warranty", "demo_warranty_booster"]
    elif fault == "two_also":
        classic["also_list_id"] = ["tax_documents", "demo_also_followup"]
    elif fault == "legacy_forms":
        payload["promo_facts"] = [{"fact_id": "implant_same_day_discount", "short_text": "Другая короткая форма."}]
    elif fault == "promo_cap":
        classic["promo_refs"] = [
            "implant_same_day_discount",
            "free_implant_consult",
            "professional_whitening_discount",
        ]
    elif fault == "inapplicable":
        classic["promo_refs"] = ["professional_whitening_discount"]
    elif fault == "unknown_package":
        classic["price_booster_id"] = "missing_package"
    elif fault == "unknown_service":
        classic["service_id"] = "missing_service"
    elif fault == "unknown_group_id":
        payload["incompatibility_groups"][0]["offer_or_fact_ids"] = [
            "implant_same_day_discount",
            "missing_offer",
        ]
    else:
        facts = json.loads((root / "demo" / "target_response" / "pricebook" / "facts.json").read_text(encoding="utf-8"))
        _with_packages(payload)
        payload["also_list_packages"][0]["body_text"] = facts["implant_same_day_discount"]["microfact_text"]
    _write_commercial(root, payload)

    with pytest.raises(D2TenantSnapshotError, match=code):
        _load(root)


def test_tenants_do_not_share_commercial_packages(tmp_path: Path) -> None:
    root = _copy_named(tmp_path, "clinic_a")
    shutil.copytree(Path("clients") / "demo", root / "clinic_b")
    for tenant in ("clinic_a", "clinic_b"):
        # Synthetic clients have no Demo page-to-topic bindings.
        widget = root / tenant / "widget_config.json"
        config = json.loads(widget.read_text(encoding="utf-8"))
        config.pop("pageMenus", None)
        widget.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
        nav = root / tenant / "target_response" / "widget_catalog.json"
        data = json.loads(nav.read_text(encoding="utf-8"))
        data["client_id"] = tenant
        nav.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    payload = _read_commercial(root, "clinic_b")
    _with_packages(payload)
    payload["price_booster_packages"][0]["package_id"] = "clinic_b_only_booster"
    payload["service_profiles"][0]["price_booster_id"] = "clinic_b_only_booster"
    _write_commercial(root, payload, "clinic_b")

    view_a = _load(root, "clinic_a")
    view_b = _load(root, "clinic_b")
    assert view_a.client_id == "clinic_a"
    assert view_b.client_id == "clinic_b"
    assert not hasattr(view_b.commercial.price_booster_packages[0], "fact_refs")
    assert "clinic_b_only_booster" not in {item.package_id for item in view_a.commercial.price_booster_packages}
    assert "clinic_b_only_booster" in {item.package_id for item in view_b.commercial.price_booster_packages}


def test_legacy_marketing_lists_are_not_d2_authority(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = _copy_named(tmp_path, "demo")
    marketing = root / "demo" / "target_response" / "marketing.yaml"
    payload = yaml.safe_load(marketing.read_text(encoding="utf-8"))
    payload["service_automatic_commercial"] = {
        "classic": {"price": {"ordered_promo_refs": [], "ordered_amplifier_refs": ["fact:tax_deduction"]}}
    }
    payload["scenario_rules"] = {"cost": {"ordered_amplifier_refs": ["fact:tax_deduction"]}}
    marketing.write_text(yaml.safe_dump(payload, allow_unicode=True), encoding="utf-8")

    import core.target_marketing_selector as selector

    def forbidden(*_args, **_kwargs):
        raise AssertionError("legacy marketing selector is not D2 authority")

    for name in (
        "_ordered_automatic_promo_refs_for_context",
        "_ordered_direct_promo_refs_for_context",
        "_ordered_promo_refs_for_context",
        "_filter_promo_refs",
        "_reserve_promo_refs",
    ):
        monkeypatch.setattr(selector, name, forbidden)

    view = _load(root)
    classic = next(item for item in view.commercial.service_profiles if item.service_id == "classic")
    assert not hasattr(classic, "promo_refs")
    assert classic.price_booster_id is None
    assert classic.also_list_id is None
    assert view.commercial.price_booster_packages == view.commercial.also_list_packages == ()
    assert os.environ["BOT_LOG_DIR"].startswith(str(tmp_path))
