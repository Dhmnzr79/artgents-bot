"""Capture a clinic pack once and derive deterministic D2 model data from it."""

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import asdict
from pathlib import Path
from types import MappingProxyType

import yaml

from core.clinic_policies_loader import validate_policy_text_refs
from core.clinic_contact_policies import parse_clinic_contact_facts_from_policies_raw

from contracts.d2_tenant_snapshot import (
    D2CommercialPack,
    D2DirectionPriceConfig,
    D2DirectionPricePack,
    D2ModelView,
    D2TenantSnapshot,
)
from contracts.response_schema import ResponseDataCatalog
from contracts.response_plan_materialization import D2AuthoredContentAuthority, D2AuthoredContentSection
from core.d2_published_offer_terms import build_d2_published_offer_terms
from core.one_call_active_service_catalog import ActiveServiceCatalogSnapshot
from core.one_call_commercial_fact_catalog import CommercialFactCatalogSnapshot
from core.response_schema_loader import ResponseSchemaLoadError, load_response_data_catalog_from_texts
from core.service_reference_catalog import ServiceReferenceCatalogSnapshot


class D2TenantSnapshotError(ValueError):
    pass


def knowledge_directory(pack_root: Path) -> Path:
    return pack_root / "md/knowledge" if pack_root.name == "demo" else pack_root / "md"


def d2_clients_root() -> Path:
    """One configured pack root for dialogue, startup and readiness."""
    return Path(os.getenv("D2_CLIENTS_ROOT") or Path(__file__).resolve().parents[1] / "clients")


_FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.DOTALL)
_HEADING = re.compile(r"^(#{1,6})\s+(.+?)(?:\s+\{#([^}]+)\})?\s*$")
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_REQUIRED_TARGET = (
    "service_catalog.json", "brand_catalog.json",
    "pricebook/facts.json",
)


def _safe_client_root(clients_root: Path, client_id: str) -> Path:
    if not client_id or client_id != client_id.strip() or "/" in client_id or "\\" in client_id or ".." in client_id:
        raise D2TenantSnapshotError("client_id_invalid")
    root = clients_root.resolve()
    client = (root / client_id).resolve()
    if client.parent != root or not client.is_dir():
        raise D2TenantSnapshotError("tenant_not_found")
    return client


def _read_set(client_root: Path) -> tuple[tuple[str, bytes], ...]:
    target = client_root / "target_response"
    required_paths = [target / item for item in _REQUIRED_TARGET]
    required_paths.append(target / "pricebook" / "services")
    for path in required_paths:
        if not path.exists():
            raise D2TenantSnapshotError(f"required_path_missing:{path.name}")
    files: list[Path] = []
    for base, pattern in ((target, "*.json"), (target, "*.yaml"), (client_root / "md", "*.md")):
        # Demo publishes its commercial catalog in JSON only.
        if pattern == "*.yaml" and client_root.name == "demo":
            continue
        if not base.is_dir():
            if base.name == "md":
                raise D2TenantSnapshotError("required_path_missing:md")
            continue
        files.extend(item for item in base.rglob(pattern)
                     if item.is_file() and item not in (target / "marketing.yaml", target / "clinic_strategy.yaml"))
    for name in ("tone.yaml", "ui.yaml", "video_catalog.yaml", "clinic_policies.yaml", "widget_config.json"):
        path = client_root / name
        if path.is_file():
            files.append(path)
    root = client_root.resolve()
    captured: list[tuple[str, bytes]] = []
    for path in sorted(set(files)):
        resolved = path.resolve()
        if root not in resolved.parents:
            raise D2TenantSnapshotError("tenant_path_escape")
        captured.append((path.relative_to(root).as_posix(), path.read_bytes()))
    return tuple(captured)


def _fingerprint(client_id: str, files: tuple[tuple[str, bytes], ...]) -> str:
    digest = hashlib.sha256()
    digest.update(b"d2-snapshot-v1\0" + client_id.encode() + b"\0")
    for path, body in files:
        digest.update(path.encode() + b"\0" + body + b"\0")
    return digest.hexdigest()


def _split_markdown(text: str) -> tuple[dict[str, object], str, tuple[D2AuthoredContentSection, ...], tuple[str, ...]]:
    metadata: dict[str, object] = {}
    match = _FRONTMATTER.match(text)
    body = text
    if match:
        raw = yaml.safe_load(match.group(1))
        metadata = raw if isinstance(raw, dict) else {}
        body = text[match.end():]
    clean = _COMMENT.sub("", body).strip()
    lines = clean.splitlines()
    headings: list[tuple[int, int, str | None]] = []
    in_fence = False
    for index, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        found = _HEADING.match(line)
        if found:
            headings.append((index, len(found.group(1)), found.group(3)))
    sections: list[D2AuthoredContentSection] = []
    diagnostics: list[str] = []
    used: set[str] = set()
    for ordinal, (start, level, explicit) in enumerate(headings, start=1):
        end = len(lines)
        for next_start, next_level, _ in headings[ordinal:]:
            if next_level <= level:
                end = next_start
                break
        section_text = "\n".join(lines[start:end]).strip()
        if not section_text:
            continue
        ref = f"a:{explicit}" if explicit else f"h:{ordinal}"
        if ref in used:
            diagnostics.append(f"duplicate_section_ref:{ref}")
            continue
        used.add(ref)
        sections.append(D2AuthoredContentSection(section_ref=ref, display_text=section_text))
    if not clean:
        diagnostics.append("content_empty")
    return metadata, clean, tuple(sections), tuple(diagnostics)


def service_topic_groups(files: tuple[tuple[str, bytes], ...]) -> dict[str, list[str]]:
    """Topic membership is independent of the smaller published price overviews."""
    raw = dict(files).get("target_response/service_topics.json")
    if raw is None:
        raise D2TenantSnapshotError("service_topics_missing")
    try:
        groups = json.loads(raw)
    except (ValueError, UnicodeError) as exc:
        raise D2TenantSnapshotError("service_topics_invalid") from exc
    if not isinstance(groups, dict) or not groups or any(
        not topic or topic != topic.strip() or not isinstance(ids, list)
        or not all(isinstance(sid, str) for sid in ids)
        for topic, ids in groups.items()
    ):
        raise D2TenantSnapshotError("service_topics_invalid")
    return groups


def load_d2_tenant_snapshot(client_id: str, *, clients_root: Path) -> D2TenantSnapshot:
    client_root = _safe_client_root(clients_root, client_id)
    first = _read_set(client_root)
    second = _read_set(client_root)
    if first != second:
        raise D2TenantSnapshotError("tenant_pack_changed_during_capture")
    texts = {path.removeprefix("target_response/"): data.decode("utf-8") for path, data in first if path.startswith("target_response/")}
    try:
        bundle = load_response_data_catalog_from_texts(texts)
    except (UnicodeDecodeError, ResponseSchemaLoadError) as exc:
        raise D2TenantSnapshotError(f"schema_load_failed:{exc}") from exc
    _direction_prices(first, bundle, client_id)
    _commercial_contract(first, bundle, client_id)
    parsed_content: list[tuple[str, dict[str, object], str, tuple[D2AuthoredContentSection, ...]]] = []
    diagnostics: list[str] = []
    for path, data in first:
        if not path.startswith("md/") or (client_id == "demo" and path.startswith("md/knowledge/")):
            continue
        metadata, body, sections, notes = _split_markdown(data.decode("utf-8"))
        diagnostics.extend(f"{path}:{note}" for note in notes)
        if not body:
            continue
        ref = Path(path).name
        parsed_content.append((ref, metadata, body, sections))
    metadata_by_ref = {ref: metadata for ref, metadata, _, _ in parsed_content}
    if client_id == "demo":
        if any(fact.incompatible_with for fact in bundle.facts.values()):
            raise D2TenantSnapshotError("demo_duplicate_compatibility_sources")
        for offer in bundle.offers:
            package = offer.package
            if package.includes or package.excludes:
                raise D2TenantSnapshotError("demo_duplicate_package_sources")
            if offer.active and offer.price.mode != "no_public_price" and (
                not package.card_copy or not package.card_copy.paragraphs
            ):
                raise D2TenantSnapshotError("demo_price_copy_missing")
        groups = service_topic_groups(first)
        service_topics = {}
        for topic, ids in groups.items():
            for service_id in ids:
                if service_id in service_topics:
                    raise D2TenantSnapshotError("duplicate_service_topic")
                service_topics[service_id] = topic
        if set(service_topics) != {sid for sid, service in bundle.services.items() if service.active}:
            raise D2TenantSnapshotError("service_topic_coverage_invalid")
    else:
        service_topics = {
            service_id: metadata_by_ref[service.content_ref]["topic"]
            for service_id, service in bundle.services.items()
            if isinstance(metadata_by_ref.get(service.content_ref, {}).get("topic"), str)
        }
    content: list[D2AuthoredContentAuthority] = []
    for ref, metadata, body, sections in parsed_content:
        direct = tuple(sorted(service_id for service_id, service in bundle.services.items() if service.content_ref == ref))
        topic = metadata.get("topic")
        # Topic FAQ documents receive only the exact services whose own
        # published service document declares that same topic.  An empty list
        # remains no relation, never an implicit wildcard.
        topical = tuple(sorted(service_id for service_id, service_topic in service_topics.items() if isinstance(topic, str) and service_topic == topic))
        content.append(D2AuthoredContentAuthority(
            source_client_id=client_id,
            content_ref=ref,
            display_text=body,
            allowed_service_ids=direct or topical,
            sections=sections,
        ))
    snapshot = D2TenantSnapshot(client_id=client_id, fingerprint=_fingerprint(client_id, first), bundle=bundle, files=first, content=tuple(content), service_topics=MappingProxyType(service_topics), diagnostics=tuple(diagnostics))
    _validated_page_menus(snapshot)
    nav_raw=dict(snapshot.files).get('target_response/widget_catalog.json')
    if nav_raw is not None:
        from contracts.widget_catalog import WidgetCatalogNavigation
        try:
            WidgetCatalogNavigation.model_validate_json(nav_raw).bind(client_id,bundle)
        except ValueError as exc:
            raise D2TenantSnapshotError('widget_catalog_invalid') from exc
    return snapshot


def _validated_page_menus(snapshot):
    from contracts.widget_config import WidgetPresentationV1
    raw = dict(snapshot.files).get('widget_config.json')
    if raw is None:return ()
    try:
        menus = WidgetPresentationV1.model_validate_json(raw).pageMenus or ()
    except ValueError as exc:
        raise D2TenantSnapshotError('widget_page_config_invalid') from exc
    if any(menu.topicId is not None and menu.topicId not in set(snapshot.service_topics.values()) for menu in menus):
        raise D2TenantSnapshotError('widget_page_topic_invalid')
    return menus


def resolve_entry_page_context(snapshot, path):
    from contracts.d2_dialogue import D2EntryPageContext
    if path is None:return None
    from contracts.widget_config import WidgetPageMenuV1
    normalized = WidgetPageMenuV1._exact_paths([path])[0]
    menu = next((menu for menu in _validated_page_menus(snapshot) if normalized in menu.paths),None)
    return D2EntryPageContext(path=normalized,topic_id=menu.topicId) if menu and menu.topicId else None


def build_d2_bundle(snapshot: D2TenantSnapshot) -> ResponseDataCatalog:
    """Return a fresh validated bundle from captured bytes, never from the filesystem."""
    texts = {
        path.removeprefix("target_response/"): data.decode("utf-8")
        for path, data in snapshot.files
        if path.startswith("target_response/")
    }
    try:
        return load_response_data_catalog_from_texts(texts)
    except (UnicodeDecodeError, ResponseSchemaLoadError) as exc:
        raise D2TenantSnapshotError(f"snapshot_bundle_invalid:{exc}") from exc


def build_d2_model_view(snapshot: D2TenantSnapshot) -> D2ModelView:
    bundle = build_d2_bundle(snapshot)
    commercial = _commercial_contract(snapshot.files, bundle, snapshot.client_id)
    if snapshot.client_id == "demo":
        # The model catalog represents fact conflicts as links. Offer conflicts stay in D2.
        for group in commercial.incompatibility_groups:
            ids = [ref for ref in group.offer_or_fact_ids if ref in bundle.facts]
            for ref in ids:
                links = bundle.facts[ref].incompatible_with
                links.extend(other for other in ids if other != ref and other not in links)
    return D2ModelView(
        client_id=snapshot.client_id,
        fingerprint=snapshot.fingerprint,
        active_service_catalog=ActiveServiceCatalogSnapshot.from_bundle(bundle),
        service_reference_catalog=ServiceReferenceCatalogSnapshot.from_bundle(bundle),
        commercial_fact_catalog=CommercialFactCatalogSnapshot.from_bundle(bundle),
        content=snapshot.content,
        approved_md_corpus=_approved_md_corpus(snapshot),
        clinic_policy_catalog_json=_clinic_policy_catalog_json(snapshot),
        brand_catalog=bundle.brands,
        published_terms=tuple(build_d2_published_offer_terms(offer=offer, source_client_id=snapshot.client_id) for offer in bundle.offers),
        direction_prices=_direction_prices(snapshot.files, bundle, snapshot.client_id),
        commercial=commercial,
    )


def validate_d2_authored_content_refs(snapshot: D2TenantSnapshot) -> tuple[str, ...]:
    """Operational pack integrity from captured data, without per-turn policy changes.

    A model's unsupported source claim still follows the existing recoverable
    dialogue path. Startup/readiness and the authoring validator reject broken
    references in the clinic's own catalog before admitting that pack.
    """
    documents = {item.content_ref: item for item in snapshot.content}
    refs = [service.content_ref for service in snapshot.bundle.services.values()]
    refs.extend(option.content_ref for service in snapshot.bundle.services.values() for option in service.options)
    missing = [ref for ref in refs if ref is not None and ref not in documents]
    for fact in snapshot.bundle.facts.values():
        if fact.detail_ref is None:
            continue
        doc, separator, anchor = fact.detail_ref.partition("#")
        content = documents.get(doc)
        if not separator or content is None or not any(
            section.section_ref == f"a:{anchor}" for section in content.sections
        ):
            missing.append(fact.detail_ref)
    return tuple(dict.fromkeys(missing))


def _approved_md_corpus(snapshot: D2TenantSnapshot) -> str:
    """Use only the captured, ordered knowledge sections for Demo."""
    if snapshot.client_id == "demo":
        parts = []
        for path, raw in snapshot.files:
            if not path.startswith("md/knowledge/"):
                continue
            if not re.fullmatch(r"md/knowledge/[0-9]+-[^/]+\.md", path):
                raise D2TenantSnapshotError("knowledge_filename_invalid")
            index = int(Path(path).name.split("-", 1)[0])
            if index != len(parts) + 1:
                raise D2TenantSnapshotError("knowledge_order_invalid")
            body = raw.decode("utf-8").replace("\r\n", "\n").strip()
            if not body:
                raise D2TenantSnapshotError("fullcontext_document_empty")
            parts.append(body)
        if not parts:
            raise D2TenantSnapshotError("fullcontext_corpus_empty")
        return "\n\n".join(parts)
    documents: list[str] = []
    for path, raw in snapshot.files:
        if not path.startswith("md/"):
            continue
        try:
            text = raw.decode("utf-8").rstrip("\n")
        except UnicodeDecodeError as exc:
            raise D2TenantSnapshotError("fullcontext_document_decode_failed") from exc
        if not text.strip():
            raise D2TenantSnapshotError("fullcontext_document_empty")
        ref = path.removeprefix("md/")
        documents.append(
            f"---BEGIN APPROVED MD:{ref}---\n{text}\n---END APPROVED MD:{ref}---"
        )
    if not documents:
        raise D2TenantSnapshotError("fullcontext_corpus_empty")
    return "\n".join(documents)


def _clinic_policy_catalog_json(snapshot: D2TenantSnapshot) -> str:
    """Expose policy references and canonical public contacts from the captured pack."""
    raw = dict(snapshot.files).get("clinic_policies.yaml")
    if raw is None:
        return json.dumps(
            {"client_id": snapshot.client_id, "policies_available": False},
            ensure_ascii=False, separators=(",", ":"), sort_keys=True,
        )
    try:
        parsed = yaml.safe_load(raw.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        raise D2TenantSnapshotError("clinic_policy_catalog_invalid") from exc
    demo = snapshot.client_id == "demo"
    validate_policy_text_refs(parsed, None if demo else lambda name: dict(snapshot.files)["md/" + name].decode("utf-8"))
    policies = parsed.get("policies") if isinstance(parsed, dict) else None
    rows: list[dict[str, str]] = []
    if isinstance(policies, dict):
        for policy_id, body in sorted(policies.items()):
            if isinstance(policy_id, str) and policy_id.strip():
                row = {"policy_id": policy_id}
                if not demo:
                    row["text_ref"] = body["text_ref"]
                rows.append(row)
    brand_rows: list[dict[str, str]] = []
    raw_brands = parsed.get("brand_alternatives") if isinstance(parsed, dict) else None
    if isinstance(raw_brands, list):
        for body in raw_brands:
            if not isinstance(body, dict):
                continue
            brand_id = body.get("requested_brand_id")
            if isinstance(brand_id, str) and brand_id.strip():
                row = {"brand_id": brand_id.strip()}
                if not demo:
                    row["text_ref"] = body["text_ref"]
                brand_rows.append(row)
    service_rows: list[dict[str, object]] = []
    raw_services = parsed.get("service_alternatives") if isinstance(parsed, dict) else None
    if isinstance(raw_services, list):
        for body in raw_services:
            if not isinstance(body, dict):
                continue
            requested = body.get("requested_service_id")
            alternatives = body.get("alternative_service_ids")
            if not isinstance(requested, str) or not requested.strip() or not isinstance(alternatives, list):
                continue
            ids = list(dict.fromkeys(item.strip() for item in alternatives
                if isinstance(item, str) and item.strip() and item.strip() != requested.strip()))[:2]
            if ids:
                service_rows.append({"requested_service_id": requested.strip(), "alternative_service_ids": ids})
    contact = parsed.get("contact") if isinstance(parsed, dict) else None
    branch_rows: list[dict[str, object]] = []
    branches = contact.get("branches") if isinstance(contact, dict) else None
    if isinstance(branches, list):
        for branch in branches:
            if not isinstance(branch, dict):
                continue
            branch_id = branch.get("branch_id")
            label = branch.get("label")
            if not isinstance(branch_id, str) or not branch_id.strip() or not isinstance(label, str) or not label.strip():
                continue
            aliases = branch.get("aliases")
            branch_rows.append({
                "branch_id": branch_id.strip(), "label": label.strip(),
                "aliases": [item.strip() for item in aliases if isinstance(item, str) and item.strip()]
                if isinstance(aliases, list) else [],
            })
    return json.dumps(
        {
            "client_id": snapshot.client_id,
            "policies_available": bool(rows),
            "policies": rows,
            "brand_policies": brand_rows,
            "service_alternatives": service_rows,
            "contact_branches": branch_rows,
            "contact_facts": asdict(parse_clinic_contact_facts_from_policies_raw(parsed)),
        },
        ensure_ascii=False, separators=(",", ":"), sort_keys=True,
    )


def _direction_prices(
    files: tuple[tuple[str, bytes], ...], bundle: ResponseDataCatalog, client_id: str,
) -> tuple[D2DirectionPriceConfig, ...]:
    raw = dict(files).get("target_response/d2_direction_prices.json")
    if raw is None:
        return ()
    offers = {offer.offer_id: offer for offer in bundle.offers}
    try:
        data = json.loads(raw)
        if client_id == "demo" and data["version"] != 2:
            raise ValueError("demo_direction_version")
        if data["version"] == 2:
            for row in data["directions"]:
                if "service_ids" in row:
                    raise ValueError("duplicate_direction_services")
                ids = row["offer_ids"]
                if not isinstance(ids, list):
                    raise ValueError("invalid_offer_ids")
                row["service_ids"] = list(dict.fromkeys(offers[i].service_id for i in ids))
        pack = D2DirectionPricePack.model_validate(data)
    except (ValueError, KeyError, TypeError) as exc:
        raise D2TenantSnapshotError("direction_price_config_invalid") from exc
    for direction in pack.directions:
        for service_id in direction.service_ids:
            service = bundle.services.get(service_id)
            if service is None or not service.active:
                raise D2TenantSnapshotError("direction_price_service_unavailable")
        for offer_id in direction.offer_ids:
            offer = offers.get(offer_id)
            if offer is None or not offer.active or offer.service_id not in direction.service_ids:
                raise D2TenantSnapshotError("direction_price_offer_unavailable")
            service = bundle.services[offer.service_id]
            if offer.option_id is not None and not any(
                option.option_id == offer.option_id and option.active for option in service.options
            ):
                raise D2TenantSnapshotError("direction_price_option_unavailable")
        if {offers[ref].service_id for ref in direction.offer_ids} != set(direction.service_ids):
            raise D2TenantSnapshotError("direction_price_service_without_offer")
    return pack.directions


_COMMERCIAL_CODES = (
    "commercial_blank",
    "commercial_package_not_single",
    "commercial_package_duplicate",
    "commercial_profile_duplicate",
    "commercial_incompatibility_duplicate",
    "commercial_incompatibility_too_small",
    "commercial_incompatibility_duplicate_ref",
)


def _commercial_error_code(exc: Exception) -> str:
    text = str(exc)
    for code in _COMMERCIAL_CODES:
        if code in text:
            return code
    return "commercial_config_invalid"


def _commercial_texts(*values: str) -> tuple[str, ...]:
    return tuple(" ".join(value.split()) for value in values)


def _commercial_contract(
    files: tuple[tuple[str, bytes], ...], bundle: ResponseDataCatalog, client_id: str,
) -> D2CommercialPack:
    for fact in bundle.facts.values():
        if fact.active and fact.kind == "promo" and fact.microfact_text is None:
            raise D2TenantSnapshotError("commercial_promo_short_missing")
    raw = dict(files).get("target_response/d2_commercial.json")
    if raw is None:
        return D2CommercialPack(version=1)
    try:
        pack = D2CommercialPack.model_validate_json(raw)
    except ValueError as exc:
        raise D2TenantSnapshotError(_commercial_error_code(exc)) from exc
    if pack.client_id is not None and pack.client_id != client_id:
        raise D2TenantSnapshotError("commercial_tenant_mismatch")
    boosters = {item.package_id: item for item in pack.price_booster_packages}
    also_lists = {item.package_id: item for item in pack.also_list_packages}
    for profile in pack.service_profiles:
        service = bundle.services.get(profile.service_id)
        if service is None or not service.active:
            raise D2TenantSnapshotError("commercial_service_unavailable")
        owned: list[str] = []
        for fact in bundle.facts.values():
            if (fact.active and fact.kind == "promo"
                    and profile.service_id in fact.allowed_service_ids
                    and profile.service_id not in fact.excluded_service_ids):
                owned.extend(_commercial_texts(fact.microfact_text, fact.text_fact))
        if profile.price_booster_id is not None:
            package = boosters.get(profile.price_booster_id)
            if package is None:
                raise D2TenantSnapshotError("commercial_package_unavailable")
            owned.append(_commercial_texts(package.body_text)[0])
        if profile.also_list_id is not None:
            package = also_lists.get(profile.also_list_id)
            if package is None:
                raise D2TenantSnapshotError("commercial_package_unavailable")
            owned.append(_commercial_texts(package.body_text)[0])
        if len(owned) != len(set(owned)):
            raise D2TenantSnapshotError("commercial_meaning_duplicate")
    offers = {offer.offer_id for offer in bundle.offers}
    for group in pack.incompatibility_groups:
        for ref in group.offer_or_fact_ids:
            fact = bundle.facts.get(ref)
            if ref not in offers and (fact is None or not fact.active):
                raise D2TenantSnapshotError("commercial_incompatibility_ref_unavailable")
    return pack
