"""Strict offline loader for the future response-data target pack (S2).

The loader accepts an explicit trusted directory and returns the frozen S1 aggregate.
Product runtime and planner readers should use ``core.target_client_data`` for cached
per-client bundles; this module stays a pure path-based loader for tests and tooling.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, NoReturn

import yaml
from pydantic import ValidationError
from yaml.nodes import MappingNode

from contracts.response_schema import ResponseDataCatalog, ResponseSchemaBundle


class DuplicateKeyError(ValueError):
    """A JSON/YAML mapping repeats a key before schema validation."""


class YamlMergeKeyError(yaml.YAMLError):
    """Target YAML forbids merge-key semantics."""


class ResponseSchemaLoadError(Exception):
    """Typed fail-closed error for one relative target-pack source."""

    def __init__(self, code: str, path: Path) -> None:
        self.code = code
        self.path = path
        super().__init__(f"{code}: {path.as_posix()}")


def _raise_load_error(code: str, path: Path, cause: BaseException) -> NoReturn:
    raise ResponseSchemaLoadError(code, path) from cause


class _TargetSafeLoader(yaml.SafeLoader):
    """SafeLoader variant with isolated resolver state and strict mappings."""

    yaml_implicit_resolvers = {
        key: list(resolvers)
        for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }

    def construct_mapping(self, node: MappingNode, deep: bool = False) -> dict[Any, Any]:
        if not isinstance(node, MappingNode):
            raise yaml.constructor.ConstructorError(
                None,
                None,
                f"expected a mapping node, but found {node.id}",
                node.start_mark,
            )
        mapping: dict[Any, Any] = {}
        for key_node, value_node in node.value:
            if key_node.value == "<<" or key_node.tag == "tag:yaml.org,2002:merge":
                raise YamlMergeKeyError("yaml_merge_key_forbidden")
            key = self.construct_object(key_node, deep=deep)
            try:
                duplicate = key in mapping
            except TypeError as exc:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    "found unhashable key",
                    key_node.start_mark,
                ) from exc
            if duplicate:
                raise DuplicateKeyError(f"duplicate_mapping_key:{key!r}")
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


for _resolver_key, _resolver_entries in list(_TargetSafeLoader.yaml_implicit_resolvers.items()):
    _TargetSafeLoader.yaml_implicit_resolvers[_resolver_key] = [
        entry
        for entry in _resolver_entries
        if entry[0] != "tag:yaml.org,2002:timestamp"
    ]


_SERVICE_CATALOG = Path("service_catalog.json")
_BRAND_CATALOG = Path("brand_catalog.json")
_CLINIC_STRATEGY = Path("clinic_strategy.yaml")
_MARKETING = Path("marketing.yaml")
_FACTS = Path("pricebook/facts.json")
_FAMILY_PRICES = Path("pricebook/family_prices.json")
_SERVICES_DIR = Path("pricebook/services")


def _load_family_prices(root: Path) -> dict[str, object]:
    path = root / _FAMILY_PRICES
    if not path.is_file():
        return {"version": 1, "records": []}
    return _read_json_mapping(path, _FAMILY_PRICES)


def _require_pack_root(pack_root: object) -> Path:
    if not isinstance(pack_root, Path):
        _raise_load_error(
            "pack_root_invalid",
            Path("."),
            TypeError("pack_root_must_be_pathlib_path"),
        )
    if not pack_root.exists():
        _raise_load_error(
            "pack_root_invalid",
            Path("."),
            FileNotFoundError(str(pack_root)),
        )
    if not pack_root.is_dir():
        _raise_load_error(
            "pack_root_invalid",
            Path("."),
            NotADirectoryError(str(pack_root)),
        )
    return pack_root


def _require_file(pack_root: Path, relative_path: Path) -> Path:
    path = pack_root / relative_path
    if not path.exists():
        _raise_load_error(
            "required_path_missing",
            relative_path,
            FileNotFoundError(str(path)),
        )
    if not path.is_file():
        _raise_load_error(
            "required_path_missing",
            relative_path,
            IsADirectoryError(str(path)),
        )
    return path


def _require_directory(pack_root: Path, relative_path: Path) -> Path:
    path = pack_root / relative_path
    if not path.exists():
        _raise_load_error(
            "required_path_missing",
            relative_path,
            FileNotFoundError(str(path)),
        )
    if not path.is_dir():
        _raise_load_error(
            "required_path_missing",
            relative_path,
            NotADirectoryError(str(path)),
        )
    return path


def _read_utf8(path: Path, relative_path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as exc:
        _raise_load_error("file_read_failed", relative_path, exc)


def _reject_duplicate_json_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    mapping: dict[str, Any] = {}
    for key, value in pairs:
        if key in mapping:
            raise DuplicateKeyError(f"duplicate_mapping_key:{key!r}")
        mapping[key] = value
    return mapping


def _read_json_mapping(path: Path, relative_path: Path) -> dict[str, Any]:
    text = _read_utf8(path, relative_path)
    return _parse_json_mapping(text, relative_path)


def _parse_json_mapping(text: str, relative_path: Path) -> dict[str, Any]:
    try:
        raw = json.loads(text, object_pairs_hook=_reject_duplicate_json_pairs)
    except DuplicateKeyError as exc:
        _raise_load_error("duplicate_key", relative_path, exc)
    except json.JSONDecodeError as exc:
        _raise_load_error("json_invalid", relative_path, exc)
    if not isinstance(raw, dict):
        _raise_load_error(
            "top_level_type_invalid",
            relative_path,
            TypeError("json_top_level_must_be_mapping"),
        )
    return raw


def _read_yaml_mapping(path: Path, relative_path: Path) -> dict[str, Any]:
    text = _read_utf8(path, relative_path)
    return _parse_yaml_mapping(text, relative_path)


def _parse_yaml_mapping(text: str, relative_path: Path) -> dict[str, Any]:
    try:
        raw = yaml.load(text, Loader=_TargetSafeLoader)
    except DuplicateKeyError as exc:
        _raise_load_error("duplicate_key", relative_path, exc)
    except yaml.YAMLError as exc:
        _raise_load_error("yaml_invalid", relative_path, exc)
    if not isinstance(raw, dict):
        _raise_load_error(
            "top_level_type_invalid",
            relative_path,
            TypeError("yaml_top_level_must_be_mapping"),
        )
    return raw


def _list_offer_files(pack_root: Path, services_dir: Path) -> list[tuple[Path, Path]]:
    try:
        entries = list(services_dir.iterdir())
    except OSError as exc:
        _raise_load_error("file_read_failed", _SERVICES_DIR, exc)
    files = sorted(
        (entry for entry in entries if entry.is_file() and entry.suffix == ".json"),
        key=lambda entry: entry.name,
    )
    return [(entry, entry.relative_to(pack_root)) for entry in files]


def load_response_schema_bundle(pack_root: Path) -> ResponseSchemaBundle:
    """Load and validate one explicit target pack without fallback or shared state."""

    root = _require_pack_root(pack_root)

    service_catalog_path = _require_file(root, _SERVICE_CATALOG)
    brand_catalog_path = _require_file(root, _BRAND_CATALOG)
    facts_path = _require_file(root, _FACTS)
    strategy_path = _require_file(root, _CLINIC_STRATEGY)
    marketing_path = _require_file(root, _MARKETING)
    services_dir = _require_directory(root, _SERVICES_DIR)

    services = _read_json_mapping(service_catalog_path, _SERVICE_CATALOG)
    brands = _read_json_mapping(brand_catalog_path, _BRAND_CATALOG)
    facts = _read_json_mapping(facts_path, _FACTS)
    strategy = _read_yaml_mapping(strategy_path, _CLINIC_STRATEGY)
    marketing = _read_yaml_mapping(marketing_path, _MARKETING)
    offers = [
        _read_json_mapping(path, relative_path)
        for path, relative_path in _list_offer_files(root, services_dir)
    ]
    family_prices = _load_family_prices(root)

    try:
        return ResponseSchemaBundle.model_validate(
            {
                "services": services,
                "brands": brands,
                "offers": offers,
                "facts": facts,
                "strategy": strategy,
                "marketing": marketing,
                "family_prices": family_prices,
            }
        )
    except ValidationError as exc:
        _raise_load_error("schema_invalid", Path("."), exc)


def _offer_rows(text: str, path: Path) -> list[dict[str, Any]]:
    """Read one offer or a service with one shared package and ordered stages."""
    raw = _parse_json_mapping(text, path)
    if "variants" not in raw:
        return [raw]

    def invalid(reason: str) -> NoReturn:
        _raise_load_error("schema_invalid", path, ValueError(reason))

    if set(raw) != {"service_id", "package", "payment_stages", "variants"}:
        invalid("offer_group_fields")
    stages, variants = raw["payment_stages"], raw["variants"]
    if not isinstance(stages, list) or not stages or any(
        not isinstance(stage, dict) or "amount" in stage for stage in stages
    ):
        invalid("offer_group_stages")
    if not isinstance(variants, list) or not variants:
        invalid("offer_group_variants")

    rows = []
    for variant in variants:
        if not isinstance(variant, dict) or variant.keys() & raw.keys():
            invalid("offer_group_override")
        amounts = variant.pop("amounts", None)
        if not isinstance(amounts, list) or len(amounts) != len(stages):
            invalid("offer_group_amount_count")
        price = variant.get("price")
        if (not isinstance(price, dict) or price.get("mode") != "fixed"
                or any(type(amount) is not int for amount in amounts)
                or sum(amounts) != price.get("amount")
                or any(stage.get("currency") != price.get("currency") for stage in stages)):
            invalid("offer_group_payment_mismatch")
        rows.append(dict(
            variant, service_id=raw["service_id"], package=raw["package"],
            payment_stages=[dict(stage, amount=amount) for stage, amount in zip(stages, amounts)],
        ))
    return rows


def _catalog_payload_from_texts(texts: dict[str, str]) -> dict[str, object]:
    required = (_SERVICE_CATALOG, _BRAND_CATALOG, _FACTS)
    for relative in required:
        if relative.as_posix() not in texts:
            _raise_load_error("required_path_missing", relative, FileNotFoundError(relative.as_posix()))
    offer_paths = sorted(
        (path for path in texts if path.startswith(f"{_SERVICES_DIR.as_posix()}/") and path.endswith(".json"))
    )
    if not offer_paths:
        _raise_load_error("required_path_missing", _SERVICES_DIR, FileNotFoundError(_SERVICES_DIR.as_posix()))
    services = _parse_json_mapping(texts[_SERVICE_CATALOG.as_posix()], _SERVICE_CATALOG)
    brands = _parse_json_mapping(texts[_BRAND_CATALOG.as_posix()], _BRAND_CATALOG)
    facts = _parse_json_mapping(texts[_FACTS.as_posix()], _FACTS)
    offers = [row for path in offer_paths for row in _offer_rows(texts[path], Path(path))]
    family_text = texts.get(_FAMILY_PRICES.as_posix())
    family_prices = {"version": 1, "records": []} if family_text is None else _parse_json_mapping(family_text, _FAMILY_PRICES)
    return {"services": services, "brands": brands, "offers": offers, "facts": facts,
            "family_prices": family_prices}


def load_response_data_catalog_from_texts(texts: dict[str, str]) -> ResponseDataCatalog:
    """Validate captured catalog data directly; legacy policies are not inputs."""
    payload = _catalog_payload_from_texts(texts)
    try:
        return ResponseDataCatalog.model_validate(payload)
    except ValidationError as exc:
        _raise_load_error("schema_invalid", Path("."), exc)


def load_response_schema_bundle_from_texts(texts: dict[str, str]) -> ResponseSchemaBundle:
    """Validate the legacy captured pack, including its required policies."""
    for relative in (_CLINIC_STRATEGY, _MARKETING):
        if relative.as_posix() not in texts:
            _raise_load_error("required_path_missing", relative, FileNotFoundError(relative.as_posix()))
    payload = _catalog_payload_from_texts(texts)
    payload["strategy"] = _parse_yaml_mapping(texts[_CLINIC_STRATEGY.as_posix()], _CLINIC_STRATEGY)
    payload["marketing"] = _parse_yaml_mapping(texts[_MARKETING.as_posix()], _MARKETING)
    try:
        return ResponseSchemaBundle.model_validate(payload)
    except ValidationError as exc:
        _raise_load_error("schema_invalid", Path("."), exc)
