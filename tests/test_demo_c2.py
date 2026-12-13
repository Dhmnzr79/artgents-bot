"""Offline integration through the widget's real HTTP endpoints and D2 store."""
from functools import partial
from hashlib import sha256
import json
from types import SimpleNamespace
from uuid import uuid4

import pytest

from contracts.response_plan import D2_OPERATION_FAILURE_TEXT, D2_PRICE_DEFERRAL_TEXT
from core import d2_http_adapter as adapter
from core.demo_c2 import DemoC2Provider, MODEL, _catalogs, parse
from local_demo_c2 import limited_transport
from tests.test_d2_http_contract import FakeProvider, http_env, post, post_sse, sse_events


@pytest.fixture
def demo(http_env, monkeypatch):
    client, db, use, root = http_env
    state = SimpleNamespace(calls=[], client=client, use=use, db=db, sid=str(uuid4()))

    def fake(**kwargs):
        state.calls.append(kwargs)
        return SimpleNamespace(choices=[SimpleNamespace(finish_reason="stop",
                               message=SimpleNamespace(content=state.raw))])

    monkeypatch.setattr(adapter, "local_demo_provider", partial(DemoC2Provider, transport=fake))

    def ask(reply, *, q="Сколько стоит?", stream=False, **kwargs):
        state.raw = reply if isinstance(reply, str) else json.dumps(reply, ensure_ascii=False)
        kwargs.setdefault("request_id", str(uuid4()))
        resp = (post_sse if stream else post)(client, sid=state.sid, q=q, **kwargs)
        assert resp.status_code == 200, resp.data.decode()
        if stream:
            events = sse_events(resp)
            assert [k for k, v in events][-2:] == ["ui", "done"], events
            return dict(events)["ui"]
        return resp.get_json()

    state.ask = ask
    return state


def offers(body):
    return body["ui"]["projected_commercial_ids"]["price_offer_ids"]


def test_full_context_replay_and_navigation(demo):
    text = "Стоимость зависит от способа установки."
    answer = demo.ask(dict(text=text, price=[dict(topic="implantation")]), request_id="same")
    assert answer["answer"].startswith(text) and "₽" in answer["answer"]
    assert offers(answer) == ["classic.one_tooth.implantium", "all_on_4.jaw.implantium", "all_on_6.jaw.implantium"]
    assert demo.ask(None, stream=True, request_id="same") == answer
    next_turn = demo.ask(None, q="", ref="price_select:all_on_4.jaw.implantium",
                         ui_revision=answer["revision"], stream=True)
    assert offers(next_turn) == ["all_on_4.jaw.implantium"]
    assert len(demo.calls) == 1
    request, = demo.calls
    assert request == dict(model=MODEL, temperature=0, reasoning_effort="none", stream=False,
                           max_tokens=1024, messages=request["messages"])
    system, user = request["messages"]
    prompt = system["content"]
    services = json.loads(prompt.split("=== Услуги ===\n")[1].splitlines()[0])
    assert "allowed_patient_stages" not in services
    policies = json.loads(prompt.split("=== CLINIC_BUSINESS_POLICIES ===\n")[1].splitlines()[0])
    assert all("text_ref" not in rule for key in ("policies", "brand_policies") for rule in policies[key])
    assert {rule["policy_id"] for rule in policies["policies"]} >= {"no_dms", "no_oms", "no_pediatric_dentistry"}
    assert any(rule["brand_id"] == "osstem" for rule in policies["brand_policies"])
    assert policies["contact_facts"]["phone_display"] and policies["service_alternatives"]
    corpus = prompt.split("=== APPROVED_MD_CORPUS ===\n", 1)[1].rsplit("\n\nСегодня ", 1)[0]
    assert sha256(corpus.encode()).hexdigest() == "47d30a5a5e31299d2c90d980da7caf2dbade95b3f09af0ea4fc8a81c570c17e3"
    assert "APRF" in prompt and "D2_META" not in prompt
    groups = json.loads(prompt.split("=== Коммерческие условия по группам услуг ===\n")[1].splitlines()[0])
    facts = {f["fact_id"]: f for g in groups for f in g["facts"]}
    expired = facts["professional_whitening_discount"]
    assert expired["active"] is False and expired["text_fact"].startswith("Срок действия истёк.")
    assert len(facts) == 10 and "installment_12" in facts
    assert all(not {"microfact_text", "catalog_label", "render_mode"}.intersection(f) for f in facts.values())
    assert facts["installment_12"]["incompatible_with"] == ["implant_same_day_discount"]
    assert {"caries", "tooth_extraction"} <= set(facts["installment_12"]["excluded_service_ids"])
    directions = json.loads(prompt.split("=== D2_DIRECTION_PRICES ===\n")[1].splitlines()[0])
    assert len(directions) == 3 and all(set(d) == {"topic_id", "service_ids"} for d in directions)
    assert next(d["service_ids"] for d in directions if d["topic_id"] == "implantation") == [
        "classic", "all_on_4", "all_on_6", "one_stage",
    ]
    scopes = {f["fact_id"]: set(g["allowed_service_ids"]) for g in groups for f in g["facts"]}
    assert scopes["sv_aprf"] == {"bone_graft", "sinus_lift"}
    assert scopes["sv_3d_diagnocat"] == {
        "classic", "one_stage", "all_on_4", "all_on_6", "zygomatic_implants", "pterygoid_implants",
    }
    assert {"tax_deduction", "implant_warranty", "fixed_price", "payment_stages"} <= facts.keys()
    assert "installment_12" in facts["implant_same_day_discount"]["incompatible_with"]
    assert not any(part.get("price_section") == "benefits" for part in next_turn["ui"]["body_parts"])
    assert demo.sid not in user["content"]
    assert post(demo.client, sid=demo.sid, q="", ref="price_select:foreign",
                request_id="fake", ui_revision=next_turn["revision"]).status_code == 400
    assert len(demo.calls) == 1


@pytest.mark.parametrize("topic", ["implantation", "prosthetics"])
def test_mixed_and_history(demo, topic):
    result = demo.ask(dict(text="Обсудите варианты с врачом.", price=[
        dict(topic=topic, service="all_on_4", jaw="upper")]), stream=True)
    assert len(offers(result)) == 3 and all(i.startswith("all_on_4.") for i in offers(result))
    assert "₽" in result["answer"] and "Обсудите" in result["answer"]
    second = demo.ask(dict(text="Уточните вариант."), q="А состав? Моя почта test@example.com")
    assert len(demo.calls) == 2 and not offers(second)
    user = demo.calls[-1]["messages"][1]["content"]
    assert "₽" not in user and "test@example.com" not in user
    assert "Обсудите" in user and "all_on_4.jaw.implantium" in user
    restored = demo.client.post("/api/widget-session", json=dict(client_id="demo", sid=demo.sid)).get_json()
    assert "₽" in restored["entries"][0]["payload"]["answer"]


@pytest.mark.parametrize("fault", [
    "empty", "wrong_sum", "missing_stage", "currency", "override", "unknown", "non_integer",
])
def test_group_rejects_bad_price_data(fault):
    from pathlib import Path
    from core.response_schema_loader import load_response_data_catalog_from_texts, ResponseSchemaLoadError

    root = Path(__file__).resolve().parents[1] / "clients/demo/target_response"
    texts = {p.relative_to(root).as_posix(): p.read_text("utf-8") for p in root.rglob("*.json")}
    path = "pricebook/services/all_on_4.json"
    data = json.loads(texts[path])
    variant = data["variants"][-1]
    if fault == "empty":
        data["variants"] = []
    elif fault == "wrong_sum":
        variant["amounts"][0] += 1
    elif fault == "missing_stage":
        variant["amounts"].pop()
    elif fault == "currency":
        variant["price"]["currency"] = "USD"
    elif fault == "override":
        variant["package"] = data["package"]
    elif fault == "unknown":
        data["typo"] = True
    else:
        variant["amounts"][0] = str(variant["amounts"][0])
    texts[path] = json.dumps(data)
    with pytest.raises(ResponseSchemaLoadError, match="schema_invalid"):
        load_response_data_catalog_from_texts(texts)


@pytest.mark.parametrize("fault", ["empty", "duplicate"])
def test_demo_requires_one_authored_composition(tmp_path, fault):
    import shutil
    from pathlib import Path
    from core.d2_tenant_snapshot import D2TenantSnapshotError, load_d2_tenant_snapshot

    shutil.copytree(Path(__file__).resolve().parents[1] / "clients/demo", tmp_path / "demo")
    file = tmp_path / "demo/target_response/pricebook/services/classic.json"
    data = json.loads(file.read_text("utf-8"))
    if fault == "empty":
        data["package"]["card_copy"]["paragraphs"] = []
    else:
        data["package"]["includes"] = ["Старое описание"]
    file.write_text(json.dumps(data), "utf-8")
    with pytest.raises(D2TenantSnapshotError, match="demo_price_copy_missing|demo_duplicate_package_sources"):
        load_d2_tenant_snapshot("demo", clients_root=tmp_path)


def test_demo_offer_buttons_match_active_profiles():
    from pathlib import Path
    from contracts.response_plan import SessionKey
    from core.d2_snapshot_sources import build_d2_snapshot_sources
    from core.d2_tenant_snapshot import build_d2_model_view, load_d2_tenant_snapshot
    from core.response_plan_materialization import _d2_price_detail_ui

    root = Path(__file__).resolve().parents[1] / "clients"
    snapshot = load_d2_tenant_snapshot("demo", clients_root=root)
    sources = build_d2_snapshot_sources(
        snapshot, model_view=build_d2_model_view(snapshot), operations=(),
        session_key=SessionKey(client_id="demo", sid="buttons"), document_ui=False,
    )
    for offer in snapshot.bundle.offers:
        if not offer.active:
            continue
        replies, actions = _d2_price_detail_ui(sources=sources, offer_ids=(offer.offer_id,))
        expected = {"includes", "stages"} if offer.service_id == "classic" else set()
        assert {a.aspect for a in actions} == {f.id for f in offer.followups} == expected, offer.offer_id
        assert {r.reply_id for r in replies} == {f"price_detail:{k}" for k in expected}


@pytest.mark.parametrize("stream", [False, True])
def test_authored_package_keeps_independent_per_tooth_notice(demo, stream):
    result = demo.ask(dict(text="", price=[dict(service="classic", brand="implantium", count=3)]),
                      stream=stream)
    row = next(p for p in result["ui"]["body_parts"] if p["kind"] == "price_card")["price"]["rows"][0]
    note, = row["condition_texts"]
    assert "за один зуб" in note and result["answer"].count(note) == 1
    assert all(result["answer"].count(p) == 1 for p in row["card_copy"]["paragraphs"])


def test_detail_is_from_single_current_receipt(demo):
    first = demo.ask(dict(text="", price=[dict(service="all_on_4", brand="implantium")]))
    assert offers(first) == ["all_on_4.jaw.implantium"]
    answer = demo.ask(dict(text="", price=[dict(detail="includes")]), q="Что входит?")
    assert D2_OPERATION_FAILURE_TEXT not in answer["answer"] and "Implantium" in answer["answer"]
    row = next(p for p in first["ui"]["body_parts"] if p["kind"] == "price_card")["price"]["rows"][0]
    assert not row["includes"] and not row["excludes"]
    for text in row["card_copy"]["paragraphs"]:
        assert first["answer"].count(text) == answer["answer"].count(text) == 1
    assert all(s in answer["answer"] for s in ("2–3 дня", "3–6 месяцев", "КТ", "отдельно"))
    stages = demo.ask(dict(text="", price=[dict(detail="stages")]), q="А этапы?")
    assert "этап" in stages["answer"].lower()
    assert len(demo.calls) == 3 and "₽" not in demo.calls[-1]["messages"][1]["content"]


@pytest.mark.parametrize("price", [dict(topic="implantation", service="veneers"),
    dict(service="foreign"), dict(service="classic", option="foreign"), dict(detail="includes"),
    dict(clarify="term", context="general_information"), dict(service="classic", patient_stage="implant_placed"),
    dict(service="classic", count=3, extent="one_tooth"),
    dict(topic="implantation", count=True), dict(service="classic", amount=10)])
def test_bad_price_never_guesses_or_retries(demo, price):
    result = demo.ask(dict(text="Пояснение.", price=[price]))
    assert "Пояснение." in result["answer"] and D2_OPERATION_FAILURE_TEXT in result["answer"]
    assert not offers(result) and len(demo.calls) == 1


@pytest.mark.parametrize("text", ["35 000 ₽", "35 тыс.", "35к", "тридцать пять тысяч рублей",
                                   "от 35000", "35\u00a0000", "35 р.", "35 тыр. рублей",
                                   "Стоимость — 3500.", "Цена 35 т. р.", "Стоимость 4500,00",
                                   "Цена 1999", "от 3500", "от 1999", "<D2_META>", '{"price":[]}'])
def test_untrusted_prose(text):
    result = parse(json.dumps(dict(text=text)), None)
    assert result.blocks[0].kind == "content" and not hasattr(result.blocks[0], "content_text")


@pytest.mark.parametrize("amount", ["35 тысяч рублей", "3500", "35 т. р.", "4500,00"])
def test_money_does_not_remove_valid_card(demo, amount):
    result = demo.ask(dict(text="Выдумка " + amount, price=[dict(service="classic")]), stream=True)
    assert "Выдумка" not in str(result) and "₽" in result["answer"] and offers(result)
    assert len(demo.calls) == 1


def test_expiration_preserves_actual_conditions_without_assuming_specific_discount():
    def catalog(**body):
        return SimpleNamespace(canonical_json=json.dumps(body))

    view = SimpleNamespace(service_reference_catalog=catalog(services=[]),
        active_service_catalog=catalog(services=[]),
        commercial_fact_catalog=catalog(facts=[
            dict(fact_id="example", allowed_service_ids=["a"], active=True,
                 text_fact="Скидка 7%", active_from="2027-01-01", active_until="2027-01-02")]))
    _, upcoming = _catalogs(view, "2026-12-31")
    assert upcoming[0]["facts"][0]["active"] is False
    _, current = _catalogs(view, "2027-01-02")
    _, expired = _catalogs(view, "2027-01-03")
    assert current[0]["facts"][0]["active"] is True
    fact = expired[0]["facts"][0]
    assert fact["active"] is False and "Скидка 7%" in fact["text_fact"]


@pytest.mark.parametrize("raw", ['{"text":"секрет"', '{"text":"секрет","text":"ещё"}',
    '{"text":"секрет","actions":[{"name":"send_lead"}]}', '{"text":"секрет","source":"a"}'])
def test_damaged_json_not_exposed(demo, raw):
    body = demo.ask(raw, stream=True)
    assert "секрет" not in str(body) and D2_OPERATION_FAILURE_TEXT in body["answer"]
    assert not body["ui"]["booking_form"] and len(demo.calls) == 1


def test_normal_cta_and_lead(demo):
    text = "All-on-4, 3–6 месяцев, скидка до 15% до 31.12.2026 или рассрочка до 12 месяцев."
    result = demo.ask(dict(text=text), q="Расскажите о вариантах")
    assert result["answer"] == text and not result["ui"]["quick_replies"] and not result["ui"]["video"]
    assert [b["label"] for b in result["ui"]["buttons"]] == ["Записаться на консультацию"]
    form = demo.ask(None, q="", ref="button:default_consult", ui_revision=result["revision"])
    assert form["ui"]["booking_form"] and len(demo.calls) == 1


@pytest.mark.parametrize("policy", [dict(age_group="child", context="current_care"),
    dict(payment_scheme="dms", payment_scheme_intent="requested_payment"),
    dict(payment_scheme="oms", payment_scheme_intent="requested_payment")])
def test_policy_is_authoritative(demo, policy):
    for reply in [dict(price=[dict(service="caries", **policy)]),
                  dict(actions=[dict(name="open_lead", **policy)])]:
        body = demo.ask(dict(text="Можно!", **reply))
        assert not offers(body) and "Можно!" not in body["answer"]
        assert not body["ui"]["buttons"] and not body["ui"]["booking_form"]


def test_actions_and_exclusive_handoff(demo):
    catalog = demo.ask(dict(text="", actions=[dict(name="catalog")]), request_id="cat", stream=True)
    assert catalog["ui"]["open_catalog"] and demo.ask(None, request_id="cat") == catalog
    phone = demo.ask(dict(text="", actions=[dict(name="contacts", fields=["phone"])]))
    assert "+7" in phone["answer"]
    form = demo.ask(dict(text="", actions=[dict(name="open_lead")]))
    assert form["ui"]["booking_form"] and form["lead_effect"]["status"] == "not_requested"
    handoff = demo.ask(dict(text="Постороннее", actions=[dict(name="open_lead"), dict(name="handoff")],
                            price=[dict(service="classic")]))
    assert "+7" in handoff["answer"] and "Постороннее" not in handoff["answer"]
    assert not offers(handoff) and not handoff["ui"]["booking_form"] and not handoff["ui"]["buttons"]
    assert len(demo.calls) == 4


def test_non_demo_does_not_enter_c2(demo):
    legacy = demo.use(FakeProvider("Обычный ответ."))
    body = demo.ask(None, client_id="nikadent")
    assert body["answer"] == "Обычный ответ." and len(legacy.inputs) == 1 and not demo.calls


def test_hard_limit_includes_errors():
    def failed():
        raise TimeoutError()
    send = limited_transport(failed, 1)
    with pytest.raises(TimeoutError):
        send()
    with pytest.raises(RuntimeError, match="budget_exhausted"):
        send()


def test_price_detail_button_and_unresolved_term(demo):
    first = demo.ask(dict(text="", price=[dict(service="classic", brand="implantium", count=1)]))
    assert offers(first) == ["classic.one_tooth.implantium"]
    detail = demo.ask(None, q="", ref="price_detail:includes", ui_revision=first["revision"])
    assert "Implantium" in detail["answer"] and len(demo.calls) == 1
    unknown = demo.ask(dict(text="", price=[dict(clarify="Люмакор-77")]))
    assert "точните" in unknown["answer"] and not offers(unknown)
    assert "₽" not in demo.calls[-1]["messages"][1]["content"]


def test_option_and_deferred_second_price(demo):
    result = demo.ask(dict(text="", price=[dict(service="sinus_lift", option="open"),
                                          dict(service="caries")]))
    assert offers(result) == ["sinus_lift.one_site.open"] and len(demo.calls) == 1
    assert D2_PRICE_DEFERRAL_TEXT in result["answer"]


def test_transport_body_and_failure_without_redirect(monkeypatch):
    from core import demo_c2
    from core.d2_live_provider import D2LiveProviderError
    requests = []

    class Http:
        def __init__(self, host, timeout):
            assert host == "api.tf.selcloud.ru" and timeout > 0

        def request(self, method, path, body, headers):
            assert method == "POST" and path == "/v1/chat/completions"
            assert headers["Authorization"] == "Bearer offline"
            requests.append(json.loads(body))

        def getresponse(self):
            return SimpleNamespace(status=307)

        def close(self):
            pass

    monkeypatch.setattr(demo_c2, "HTTPSConnection", Http)
    monkeypatch.setenv("SELECTEL_API_KEY", "offline")
    body = dict(model=MODEL, reasoning_effort="none", messages=[], stream=False)
    with pytest.raises(D2LiveProviderError, match="307"):
        demo_c2.selectel(**body)
    assert requests == [body]


def test_direction_offer_order_is_the_only_demo_service_source():
    from pathlib import Path
    from core.d2_tenant_snapshot import D2TenantSnapshotError, _direction_prices, load_d2_tenant_snapshot

    snapshot = load_d2_tenant_snapshot("demo", clients_root=Path("clients").resolve())
    path = "target_response/d2_direction_prices.json"
    data = json.loads(dict(snapshot.files)[path])
    row = data["directions"][0]
    row["offer_ids"].reverse()

    def load(tenant):
        return _direction_prices(((path, json.dumps(data).encode()),), snapshot.bundle, tenant)

    assert load("demo")[0].service_ids[0] == "one_stage"
    row["service_ids"] = list(load("demo")[0].service_ids)
    with pytest.raises(D2TenantSnapshotError, match="direction_price_config_invalid"):
        load("demo")
    data["version"] = 1
    with pytest.raises(D2TenantSnapshotError, match="direction_price_config_invalid"):
        load("another")
