"""Isolated response-plan contracts for the one-call lower path (RESPONSE-PLAN-1)."""

from __future__ import annotations

from contracts.d2_dialogue_result import DiscussionScope
from typing import Annotated, Literal, Self, Union

from contracts.response_schema import PriceCardCopy, RequestedDisplayPolicy
from contracts.lead_consent import LeadConsentPrompt

from pydantic import AfterValidator, BaseModel, ConfigDict, Discriminator, Field, Tag, model_validator

ResponseRoute = Literal["ANSWER", "ADMIN", "CLARIFY"]
ResponseMode = Literal["standard", "contacts", "medical_terminal", "spam_warn", "spam_closed"]
ContextStrategy = Literal["full_context", "hybrid"]
ResponseScope = Literal["service", "topic", "clinic", "mixed"]
FactApplicability = Literal["clinic_wide", "topic_scoped", "service_scoped"]
PricePlanKind = Literal["none", "single", "multi"]
ExecutionKind = Literal["composer", "code_owned_terminal"]
CodeOwnedAuthority = Literal["contacts", "governed_ui", "deterministic_policy_terminal"]
ResolvedPriceOwner = Literal[
    "canonical_single",
    "canonical_multi",
]
FactRole = Literal["requested_fact", "promo", "automatic_amplifier"]
RequiredOfferConditionId = Literal[
    "per_jaw",
    "per_tooth",
    "package_includes",
    "mandatory_exclusion",
    "ct_separate",
    "bone_grafting_separate",
]
RequiredOfferConditionCompleteness = Literal["complete", "unknown", "incomplete"]
DiagnosticClass = Literal[
    "model_contract_violation",
    "canonical_correction",
    "optional_resolution",
]
PlanDiagnosticCode = Literal[
    "requested_fact_unknown",
    "requested_fact_inapplicable",
    "explicit_only_automatic_suppressed",
    "optional_candidate_unavailable",
    "service_value_out_of_scope",
    "model_contract_violation",
    "materialization_unsupported_price_mode",
    "materialization_price_conditions_incomplete",
    "materialization_price_unit_incompatible",
    "materialization_optional_unavailable",
]
TransportKind = Literal["blocking", "streaming"]
TerminalState = Literal[
    "none",
    "admin",
    "contacts",
    "clarify",
    "medical_terminal",
    "spam_warn",
    "spam_closed",
]

ALLOWED_ROUTE_MODE_PAIRS: frozenset[tuple[ResponseRoute, ResponseMode]] = frozenset(
    {
        ("ANSWER", "standard"),
        ("ANSWER", "contacts"),
        ("ADMIN", "standard"),
        ("ADMIN", "medical_terminal"),
        ("ADMIN", "spam_warn"),
        ("ADMIN", "spam_closed"),
        ("CLARIFY", "standard"),
    }
)
COMPOSER_ROUTE_MODE_PAIRS: frozenset[tuple[ResponseRoute, ResponseMode]] = frozenset(
    {
        ("ANSWER", "standard"),
        ("ADMIN", "standard"),
        ("ADMIN", "medical_terminal"),
        ("CLARIFY", "standard"),
    }
)
CODE_OWNED_ROUTE_MODE_PAIRS: frozenset[tuple[ResponseRoute, ResponseMode]] = frozenset(
    {
        ("ANSWER", "contacts"),
        ("ADMIN", "standard"),
        ("ADMIN", "medical_terminal"),
        ("ADMIN", "spam_warn"),
        ("ADMIN", "spam_closed"),
    }
)
COMPOSER_TERMINAL_OUTCOME_PAIRS: frozenset[tuple[ResponseRoute, ResponseMode]] = frozenset(
    {
        ("ANSWER", "contacts"),
        ("ADMIN", "standard"),
        ("ADMIN", "medical_terminal"),
    }
)

DIAGNOSTIC_CLASSIFICATION: dict[PlanDiagnosticCode, DiagnosticClass] = {
    "requested_fact_unknown": "model_contract_violation",
    "requested_fact_inapplicable": "model_contract_violation",
    "optional_candidate_unavailable": "optional_resolution",
    "explicit_only_automatic_suppressed": "optional_resolution",
    "service_value_out_of_scope": "optional_resolution",
    "model_contract_violation": "model_contract_violation",
    "materialization_unsupported_price_mode": "optional_resolution",
    "materialization_price_conditions_incomplete": "optional_resolution",
    "materialization_price_unit_incompatible": "optional_resolution",
    "materialization_optional_unavailable": "optional_resolution",
}

EXPECTED_TERMINAL_STATE: dict[tuple[ResponseRoute, ResponseMode], tuple[TerminalState, bool]] = {
    ("ANSWER", "standard"): ("none", False),
    ("ANSWER", "contacts"): ("contacts", False),
    ("ADMIN", "standard"): ("admin", False),
    ("ADMIN", "medical_terminal"): ("medical_terminal", False),
    ("ADMIN", "spam_warn"): ("spam_warn", False),
    ("ADMIN", "spam_closed"): ("spam_closed", False),
    ("CLARIFY", "standard"): ("clarify", True),
}


def _require_non_blank(value: str) -> str:
    if not value.strip():
        raise ValueError("string_must_not_be_blank")
    return value


def _unique_non_blank_ids(values: tuple[str, ...], *, duplicate_error: str) -> tuple[str, ...]:
    seen: set[str] = set()
    for item in values:
        if item != item.strip():
            raise ValueError("candidate_id_whitespace_padded")
        if not item:
            raise ValueError("candidate_id_blank")
        if item in seen:
            raise ValueError(duplicate_error)
        seen.add(item)
    return values


def _unique_requested_fact_ids(values: tuple[str, ...]) -> tuple[str, ...]:
    return _unique_non_blank_ids(values, duplicate_error="requested_fact_id_duplicate")


def _unique_promo_candidate_ids(values: tuple[str, ...]) -> tuple[str, ...]:
    return _unique_non_blank_ids(values, duplicate_error="promo_candidate_id_duplicate")


def _unique_amplifier_candidate_ids(values: tuple[str, ...]) -> tuple[str, ...]:
    return _unique_non_blank_ids(values, duplicate_error="amplifier_candidate_id_duplicate")


def _unique_commercial_facts(
    facts: tuple["CommercialFactCandidate", ...],
) -> tuple["CommercialFactCandidate", ...]:
    seen: set[str] = set()
    for fact in facts:
        if fact.fact_id in seen:
            raise ValueError("commercial_fact_id_duplicate")
        seen.add(fact.fact_id)
    return facts


def _unique_required_conditions(
    conditions: tuple["RequiredOfferConditionBlock", ...],
) -> tuple["RequiredOfferConditionBlock", ...]:
    seen: set[str] = set()
    for condition in conditions:
        if condition.condition_id in seen:
            raise ValueError("required_condition_id_duplicate")
        seen.add(condition.condition_id)
    return conditions


NonBlankStr = Annotated[str, AfterValidator(_require_non_blank)]
UniqueRequestedFactIds = Annotated[tuple[str, ...], AfterValidator(_unique_requested_fact_ids)]
UniquePromoCandidateIds = Annotated[tuple[str, ...], AfterValidator(_unique_promo_candidate_ids)]
UniqueAmplifierCandidateIds = Annotated[
    tuple[str, ...],
    AfterValidator(_unique_amplifier_candidate_ids),
]
UniqueCommercialFacts = Annotated[
    tuple["CommercialFactCandidate", ...],
    AfterValidator(_unique_commercial_facts),
]
UniqueRequiredOfferConditions = Annotated[
    tuple["RequiredOfferConditionBlock", ...],
    AfterValidator(_unique_required_conditions),
]


class ResponsePlanModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SessionKey(ResponsePlanModel):
    client_id: NonBlankStr
    sid: NonBlankStr


class RouteModePair(ResponsePlanModel):
    route: ResponseRoute
    mode: ResponseMode

    @model_validator(mode="after")
    def _validate_pair(self) -> Self:
        if (self.route, self.mode) not in ALLOWED_ROUTE_MODE_PAIRS:
            raise ValueError("route_mode_conflict")
        return self


def all_allowed_route_mode_pairs() -> tuple[RouteModePair, ...]:
    return tuple(
        RouteModePair(route=route, mode=mode)
        for route, mode in sorted(ALLOWED_ROUTE_MODE_PAIRS)
    )


class PlanDiagnostic(ResponsePlanModel):
    code: PlanDiagnosticCode
    detail: str | None = None
    classification: DiagnosticClass

    @model_validator(mode="before")
    @classmethod
    def _assign_classification(cls, data: object) -> object:
        if isinstance(data, dict) and "classification" not in data:
            code = data.get("code")
            if code in DIAGNOSTIC_CLASSIFICATION:
                data = {**data, "classification": DIAGNOSTIC_CLASSIFICATION[code]}
        return data

    @model_validator(mode="after")
    def _validate_classification(self) -> Self:
        expected = DIAGNOSTIC_CLASSIFICATION[self.code]
        if self.classification != expected:
            raise ValueError("diagnostic_classification_mismatch")
        return self


class ResponseCaps(ResponsePlanModel):
    max_service_value: int = Field(default=1, ge=0)
    max_promo: int = Field(default=2, ge=0)
    max_automatic_amplifiers: int = Field(default=2, ge=0)


class CanonicalContactCandidate(ResponsePlanModel):
    source_client_id: NonBlankStr
    phone: NonBlankStr


class CodeOwnedTerminalCandidate(ResponsePlanModel):
    source_client_id: NonBlankStr
    route: ResponseRoute
    mode: ResponseMode
    authority: CodeOwnedAuthority
    display_text: NonBlankStr
    canonical_contact: CanonicalContactCandidate | None = None

    @model_validator(mode="after")
    def _validate_terminal(self) -> Self:
        if (self.route, self.mode) not in ALLOWED_ROUTE_MODE_PAIRS:
            raise ValueError("route_mode_conflict")
        if self.route == "ANSWER" and self.mode == "contacts":
            if self.authority != "contacts":
                raise ValueError("terminal_authority_invalid")
            if self.canonical_contact is None:
                raise ValueError("contacts_terminal_requires_contact")
        if self.route == "ADMIN":
            if self.authority not in {"governed_ui", "deterministic_policy_terminal"}:
                raise ValueError("terminal_authority_invalid")
        if self.route == "CLARIFY":
            raise ValueError("clarify_terminal_forbidden")
        return self


class ComposerSelectedRouteAuthority(ResponsePlanModel):
    kind: Literal["composer_selected"] = "composer_selected"
    allowed_route_modes: tuple[RouteModePair, ...]
    terminal_candidates: tuple[CodeOwnedTerminalCandidate, ...] = ()

    @model_validator(mode="after")
    def _validate_authority(self) -> Self:
        if not self.allowed_route_modes:
            raise ValueError("allowed_route_modes_empty")
        allowed_pairs = [(item.route, item.mode) for item in self.allowed_route_modes]
        if len(allowed_pairs) != len(set(allowed_pairs)):
            raise ValueError("allowed_route_modes_duplicate")
        candidate_pairs = {(item.route, item.mode) for item in self.terminal_candidates}
        if len(candidate_pairs) != len(self.terminal_candidates):
            raise ValueError("terminal_candidate_duplicate")
        for pair in allowed_pairs:
            if pair not in ALLOWED_ROUTE_MODE_PAIRS:
                raise ValueError("route_mode_conflict")
            if pair in COMPOSER_TERMINAL_OUTCOME_PAIRS and pair not in candidate_pairs:
                raise ValueError("terminal_candidate_missing")
        for terminal in self.terminal_candidates:
            pair = (terminal.route, terminal.mode)
            if pair not in COMPOSER_TERMINAL_OUTCOME_PAIRS:
                raise ValueError("terminal_candidate_invalid_pair")
            if pair not in allowed_pairs:
                raise ValueError("terminal_candidate_not_allowed")
        return self


class DeterministicBypassRouteAuthority(ResponsePlanModel):
    kind: Literal["deterministic_bypass"] = "deterministic_bypass"
    route_mode: RouteModePair
    terminal_candidate: CodeOwnedTerminalCandidate

    @model_validator(mode="after")
    def _validate_authority(self) -> Self:
        pair = (self.route_mode.route, self.route_mode.mode)
        if pair not in CODE_OWNED_ROUTE_MODE_PAIRS:
            raise ValueError("route_mode_conflict")
        if (self.terminal_candidate.route, self.terminal_candidate.mode) != pair:
            raise ValueError("terminal_candidate_mismatch")
        return self


def _route_authority_discriminator(value: object) -> str:
    if isinstance(value, dict):
        kind = value.get("kind")
        if kind in {"composer_selected", "deterministic_bypass"}:
            return kind
    kind = getattr(value, "kind", None)
    if kind in {"composer_selected", "deterministic_bypass"}:
        return kind
    raise ValueError("route_authority_kind_invalid")


RouteAuthority = Annotated[
    Union[
        Annotated[ComposerSelectedRouteAuthority, Tag("composer_selected")],
        Annotated[DeterministicBypassRouteAuthority, Tag("deterministic_bypass")],
    ],
    Discriminator(_route_authority_discriminator),
]


class CanonicalSinglePriceCandidate(ResponsePlanModel):
    source_client_id: NonBlankStr
    offer_id: NonBlankStr
    display_text: NonBlankStr
    amount: int = Field(ge=0)
    currency: NonBlankStr
    billing_unit: NonBlankStr


class CanonicalMultiPriceCandidate(ResponsePlanModel):
    source_client_id: NonBlankStr
    offer_ids: tuple[NonBlankStr, ...]
    display_text: NonBlankStr

    @model_validator(mode="after")
    def _validate_offer_ids(self) -> Self:
        if not (2 <= len(self.offer_ids) <= 3):
            raise ValueError("multi_price_requires_two_or_three_offers")
        if len(self.offer_ids) != len(set(self.offer_ids)):
            raise ValueError("multi_price_duplicate_offer_ids")
        return self


class FrozenPriceOfferRow(ResponsePlanModel):
    source_client_id: NonBlankStr
    offer_id: NonBlankStr
    service_id: NonBlankStr
    offer_label: NonBlankStr
    amount: int = Field(ge=0)
    currency: NonBlankStr
    billing_unit: NonBlankStr
    option_id: NonBlankStr | None = None
    brand_id: NonBlankStr | None = None


D2PriceMode = Literal["fixed", "from", "range", "no_public_price"]
D2PartFailureReason = Literal[
    "d2_operation_invalid",
    "d2_no_price_candidates",
    "d2_no_scope_price_candidates",
    "d2_model_prose_empty",
    "d2_model_prose_money",
    "d2_model_prose_link",
    "d2_content_source_missing",
    "d2_price_detail_context_ambiguous",
    "d2_commercial_fact_unavailable",
]
D2ResultStatus = Literal["complete", "degraded", "failed"]
D2ContentPublication = Literal["model_prose"]
D2_PRICE_DEFERRAL_TEXT = "Стоимость следующей услуги можно спросить следующим сообщением"
D2_CLARIFICATION_DEFERRAL_TEXT = "Этот вопрос пока отложим. Его можно задать следующим сообщением."
D2_OPERATION_FAILURE_TEXT = "Не получилось подготовить эту часть ответа. Попробуйте спросить отдельно."


class D2FrozenPriceRow(ResponsePlanModel):
    """A price row frozen from one verified target offer for the D2 path."""

    source_client_id: NonBlankStr
    offer_id: NonBlankStr
    service_id: NonBlankStr
    mode: D2PriceMode
    display_text: NonBlankStr
    service_name: NonBlankStr | None = None
    variant_label: NonBlankStr | None = None
    price_display_text: NonBlankStr | None = None
    scope_text: NonBlankStr | None = None
    amount: int | None = Field(default=None, ge=0)
    min_amount: int | None = Field(default=None, ge=0)
    max_amount: int | None = Field(default=None, ge=0)
    currency: NonBlankStr | None = None
    billing_unit: NonBlankStr | None = None
    approved_text: NonBlankStr | None = None
    condition_texts: tuple[NonBlankStr, ...] = ()
    includes: tuple[NonBlankStr, ...] = ()
    excludes: tuple[NonBlankStr, ...] = ()
    card_copy: PriceCardCopy | None = None
    stages: tuple[NonBlankStr, ...] = ()

    @model_validator(mode="after")
    def _validate_mode_values(self) -> Self:
        if self.mode == "fixed":
            if self.amount is None or self.currency is None or self.billing_unit is None:
                raise ValueError("d2_fixed_price_metadata_required")
            if any(value is not None for value in (self.min_amount, self.max_amount, self.approved_text)):
                raise ValueError("d2_fixed_price_metadata_conflict")
        elif self.mode == "from":
            if self.min_amount is None or self.currency is None or self.billing_unit is None:
                raise ValueError("d2_from_price_metadata_required")
            if any(value is not None for value in (self.amount, self.max_amount, self.approved_text)):
                raise ValueError("d2_from_price_metadata_conflict")
        elif self.mode == "range":
            if (
                self.min_amount is None
                or self.max_amount is None
                or self.currency is None
                or self.billing_unit is None
            ):
                raise ValueError("d2_range_price_metadata_required")
            if self.min_amount > self.max_amount:
                raise ValueError("d2_price_range_invalid")
            if self.amount is not None or self.approved_text is not None:
                raise ValueError("d2_range_price_metadata_conflict")
        elif self.mode == "no_public_price":
            if self.approved_text is None:
                raise ValueError("d2_no_public_price_text_required")
            if any(
                value is not None
                for value in (
                    self.amount,
                    self.min_amount,
                    self.max_amount,
                    self.currency,
                    self.billing_unit,
                )
            ):
                raise ValueError("d2_no_public_price_metadata_conflict")
        return self


class D2FrozenPriceBlock(ResponsePlanModel):
    source_client_id: NonBlankStr
    rows: tuple[D2FrozenPriceRow, ...]
    presentation: Literal["options", "detail"]

    @model_validator(mode="after")
    def _validate_rows(self) -> Self:
        if not self.rows:
            raise ValueError("d2_price_rows_out_of_bounds")
        if self.presentation == "detail" and len(self.rows) != 1:
            raise ValueError("d2_price_detail_requires_one_offer")
        seen: set[str] = set()
        for row in self.rows:
            if row.source_client_id != self.source_client_id:
                raise ValueError("d2_price_row_owner_mismatch")
            if row.offer_id in seen:
                raise ValueError("d2_price_row_duplicate")
            seen.add(row.offer_id)
        return self


class D2FrozenPriceDetailRow(ResponsePlanModel):
    source_client_id: NonBlankStr
    offer_id: NonBlankStr
    service_id: NonBlankStr
    service_name: NonBlankStr
    label: NonBlankStr
    includes: tuple[NonBlankStr, ...] | PriceCardCopy = ()
    excludes: tuple[NonBlankStr, ...] = ()
    stages: tuple[NonBlankStr, ...] = ()
    missing: bool = False


class D2FrozenPriceDetailBlock(ResponsePlanModel):
    source_client_id: NonBlankStr
    request_id: NonBlankStr
    aspect: Literal["includes", "stages"]
    rows: tuple[D2FrozenPriceDetailRow, ...]

    @model_validator(mode="after")
    def _validate_rows(self) -> Self:
        if not self.rows or len({row.offer_id for row in self.rows}) != len(self.rows):
            raise ValueError("d2_price_detail_rows_invalid")
        if len({(row.service_id, row.service_name) for row in self.rows}) != 1:
            raise ValueError("d2_price_detail_service_mismatch")
        if any(row.source_client_id != self.source_client_id for row in self.rows):
            raise ValueError("d2_price_detail_owner_mismatch")
        if any(isinstance(row.includes, PriceCardCopy) for row in self.rows) and any(
            row.includes and not isinstance(row.includes, PriceCardCopy) for row in self.rows
        ):
            raise ValueError("d2_price_detail_mixed_formats")
        for row in self.rows:
            if isinstance(row.includes, PriceCardCopy) and (not row.includes.paragraphs or row.excludes):
                raise ValueError("d2_price_detail_copy_invalid")
            if row.missing and (row.includes or row.excludes or row.stages):
                raise ValueError("d2_price_detail_missing_has_data")
            if not row.missing and (
                (self.aspect == "includes" and (not row.includes or row.stages))
                or (self.aspect == "stages" and (not row.stages or row.includes or row.excludes))
            ):
                raise ValueError("d2_price_detail_aspect_data_mismatch")
        return self


class InformationSourceBlock(ResponsePlanModel):
    """Model prose with optional verified document provenance."""

    request_id: NonBlankStr
    source_client_id: NonBlankStr
    # FullContext prose may have no single document provenance.  In that case
    # this is deliberately null; it must not be invented from the question.
    content_ref: NonBlankStr | None
    display_text: NonBlankStr
    source_section_refs: tuple[NonBlankStr, ...] = ()
    publication: D2ContentPublication = "model_prose"
    snapshot_fingerprint: NonBlankStr = "fixture"
    replacement_reason: D2PartFailureReason | None = None

    @model_validator(mode="after")
    def _validate_publication(self) -> Self:
        if self.replacement_reason is not None:
            raise ValueError("d2_content_replacement_reason_forbidden")
        return self


class D2ExactTextBlock(ResponsePlanModel):
    """Code-owned local clarification or reference result; not model prose."""
    request_id: NonBlankStr
    source_client_id: NonBlankStr
    display_text: NonBlankStr
    requested_fact_ids: tuple[str, ...] = ()
    promo_fact_ids: tuple[str, ...] = ()
    policy_ids: tuple[str, ...] = ()


class D2ContactFactBlock(ResponsePlanModel):
    """Exact tenant contact data attached to one D2 request part."""

    request_id: NonBlankStr
    source_client_id: NonBlankStr
    display_text: NonBlankStr
    phone: NonBlankStr | None = None


class D2PolicyFactBlock(ResponsePlanModel):
    """Exact tenant policy text attached to one D2 request part."""

    request_id: NonBlankStr
    source_client_id: NonBlankStr
    policy_ids: tuple[NonBlankStr, ...]
    display_text: NonBlankStr

    @model_validator(mode="after")
    def _validate_policy_ids(self) -> Self:
        if len(self.policy_ids) != len(set(self.policy_ids)):
            raise ValueError("d2_policy_fact_block_duplicate_ids")
        return self


class D2PartFailureBlock(ResponsePlanModel):
    """Frozen clinic-owned text for a recoverable D2 request-part failure."""

    request_id: NonBlankStr
    source_client_id: NonBlankStr
    message_id: NonBlankStr
    reason: D2PartFailureReason
    display_text: NonBlankStr


class D2PartDeferredBlock(ResponsePlanModel):
    """Frozen notice for an explicitly deferred task; not an automatic queue."""

    request_id: NonBlankStr
    source_client_id: NonBlankStr
    display_text: NonBlankStr = D2_PRICE_DEFERRAL_TEXT

    @model_validator(mode="after")
    def _validate_display_text(self) -> Self:
        if self.display_text not in {D2_PRICE_DEFERRAL_TEXT, D2_CLARIFICATION_DEFERRAL_TEXT}:
            raise ValueError("d2_deferred_part_display_text_invalid")
        return self


class PricePlan(ResponsePlanModel):
    kind: PricePlanKind
    single: CanonicalSinglePriceCandidate | None = None
    multi: CanonicalMultiPriceCandidate | None = None
    offer_rows: tuple[FrozenPriceOfferRow, ...] = ()
    offer_applicable: bool = True

    @model_validator(mode="after")
    def _validate_shape(self) -> Self:
        if self.kind == "none":
            if self.single is not None or self.multi is not None:
                raise ValueError("none_price_plan_must_be_empty")
            if self.offer_rows:
                raise ValueError("none_price_plan_forbids_offer_rows")
            return self
        if self.kind == "single":
            if self.single is None or self.multi is not None:
                raise ValueError("single_price_plan_requires_one_block")
        elif self.kind == "multi":
            if self.single is not None or self.multi is None:
                raise ValueError("multi_price_plan_requires_combined_block")
        else:
            raise ValueError("unknown_price_plan_kind")
        if self.offer_rows:
            self._validate_offer_rows()
        return self

    def _validate_offer_rows(self) -> None:
        row_ids = [row.offer_id for row in self.offer_rows]
        if len(row_ids) != len(set(row_ids)):
            raise ValueError("price_plan_offer_rows_duplicate")
        if self.kind == "single":
            assert self.single is not None
            if row_ids != [self.single.offer_id]:
                raise ValueError("price_plan_single_row_order_mismatch")
            row = self.offer_rows[0]
            if row.source_client_id != self.single.source_client_id:
                raise ValueError("price_plan_single_row_owner_mismatch")
            if (
                row.amount != self.single.amount
                or row.currency != self.single.currency
                or row.billing_unit != self.single.billing_unit
            ):
                raise ValueError("price_plan_single_row_metadata_mismatch")
        elif self.kind == "multi":
            assert self.multi is not None
            if row_ids != list(self.multi.offer_ids):
                raise ValueError("price_plan_multi_row_order_mismatch")
            for row in self.offer_rows:
                if row.source_client_id != self.multi.source_client_id:
                    raise ValueError("price_plan_multi_row_owner_mismatch")


class RequiredOfferConditionOfferEntry(ResponsePlanModel):
    offer_id: NonBlankStr
    display_text: NonBlankStr
    offer_label: NonBlankStr | None = None


class RequiredOfferConditionBlock(ResponsePlanModel):
    source_client_id: NonBlankStr
    condition_id: RequiredOfferConditionId
    completeness: RequiredOfferConditionCompleteness = "unknown"
    display_text: NonBlankStr | None = None
    entries: tuple[RequiredOfferConditionOfferEntry, ...] = ()
    applies_to_all_offers: bool = False

    @model_validator(mode="after")
    def _validate_content(self) -> Self:
        if self.applies_to_all_offers and self.entries:
            raise ValueError("applies_to_all_offers_conflicts_with_entries")
        if self.entries and self.display_text:
            raise ValueError("condition_display_text_and_entries_conflict")
        if self.entries:
            seen: set[str] = set()
            for entry in self.entries:
                if entry.offer_id in seen:
                    raise ValueError("required_condition_offer_entry_duplicate")
                seen.add(entry.offer_id)
            return self
        if self.display_text is None or not self.display_text.strip():
            raise ValueError("condition_requires_display_or_entries")
        return self


class ServiceOptionEntry(ResponsePlanModel):
    service_id: NonBlankStr
    display_name: NonBlankStr
    short_description: NonBlankStr | None = None


class ServiceOptionsBlock(ResponsePlanModel):
    source_client_id: NonBlankStr
    strategy_reference: NonBlankStr
    options: tuple[ServiceOptionEntry, ...]

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if not self.options:
            raise ValueError("service_options_block_empty")
        if len(self.options) > 3:
            raise ValueError("service_options_block_exceeds_max")
        seen: set[str] = set()
        for option in self.options:
            if option.service_id in seen:
                raise ValueError("service_options_duplicate_service_id")
            seen.add(option.service_id)
        return self


class AuthoredServiceAlternativeBlock(ResponsePlanModel):
    source_client_id: NonBlankStr
    requested_service_id: NonBlankStr
    approved_text: NonBlankStr
    options: tuple[ServiceOptionEntry, ...] = ()
    options_unambiguous_topic_id: str | None = None

    @model_validator(mode="after")
    def _validate_block(self) -> Self:
        if len(self.options) > 3:
            raise ValueError("authored_alternative_options_exceeds_max")
        seen: set[str] = set()
        for option in self.options:
            if option.service_id in seen:
                raise ValueError("authored_alternative_duplicate_service_id")
            seen.add(option.service_id)
        return self


class CommercialFactCandidate(ResponsePlanModel):
    fact_id: NonBlankStr
    display_text: NonBlankStr
    explicit_only: bool = False
    allowed_roles: tuple[FactRole, ...]
    applicability: FactApplicability
    allowed_topic_ids: tuple[str, ...] = ()
    allowed_service_ids: tuple[str, ...] = ()
    source_client_id: NonBlankStr
    requires_implant_scope: bool = False
    requested_display_policy: RequestedDisplayPolicy | None = None

    @model_validator(mode="after")
    def _validate_roles(self) -> Self:
        if not self.allowed_roles:
            raise ValueError("commercial_fact_requires_allowed_roles")
        if self.explicit_only and "requested_fact" not in self.allowed_roles:
            raise ValueError("explicit_only_requires_requested_fact_role")
        if self.requires_implant_scope and not self.allowed_topic_ids and not self.allowed_service_ids:
            raise ValueError("implant_scope_requires_allowed_metadata")
        return self


class ServiceValueCandidate(ResponsePlanModel):
    fact_id: NonBlankStr
    display_text: NonBlankStr
    source_client_id: NonBlankStr


class TextualCtaCandidate(ResponsePlanModel):
    source_client_id: NonBlankStr
    text: NonBlankStr


class UiQuickReplyCandidate(ResponsePlanModel):
    source_client_id: NonBlankStr
    reply_id: NonBlankStr
    label: NonBlankStr


class UiButtonCandidate(ResponsePlanModel):
    source_client_id: NonBlankStr
    button_id: NonBlankStr
    label: NonBlankStr
    action_kind: Literal["contact", "cta", "widget", "video"]


class UiWidgetCandidate(ResponsePlanModel):
    source_client_id: NonBlankStr
    widget_offer_id: NonBlankStr


class UiVideoCandidate(ResponsePlanModel):
    source_client_id: NonBlankStr
    video_id: NonBlankStr


class D2PriceDetailUiAction(ResponsePlanModel):
    source_client_id: NonBlankStr
    reply_id: NonBlankStr
    aspect: Literal["includes", "stages"]
    service_id: NonBlankStr
    offer_ids: tuple[NonBlankStr, ...]

    @model_validator(mode="after")
    def _validate_offers(self) -> Self:
        if not self.offer_ids or len(self.offer_ids) != len(set(self.offer_ids)):
            raise ValueError("d2_price_detail_action_offers_invalid")
        return self


class D2PriceSelectUiAction(ResponsePlanModel):
    source_client_id: NonBlankStr
    reply_id: NonBlankStr
    offer_id: NonBlankStr
    service_id: NonBlankStr
    service_name: NonBlankStr | None = None
    discussion_scope: DiscussionScope


def _validate_price_select_ui_actions(*, actions, replies, price):
    if not actions:
        return
    if price is None:
        raise ValueError("d2_price_select_without_price")
    rows = {row.offer_id: row for row in price.rows}
    reply_ids = {reply.reply_id for reply in replies}
    if len({action.reply_id for action in actions}) != len(actions):
        raise ValueError("d2_price_select_duplicate")
    if len({action.offer_id for action in actions}) != len(actions):
        raise ValueError("d2_price_select_duplicate_offer")
    services = {row.service_id for row in price.rows}
    if not set(rows).issubset({a.offer_id for a in actions}):
        raise ValueError("d2_price_select_source_mismatch")
    volumes = {action.discussion_scope.volume.model_dump_json()
               if action.discussion_scope.volume is not None else None for action in actions}
    if len(volumes) != 1:
        raise ValueError("d2_price_select_scope_mismatch")
    for action in actions:
        row = rows.get(action.offer_id)
        target = action.discussion_scope.target
        if (price.source_client_id != action.source_client_id
                or (row is not None and (row.service_id != action.service_id
                    or row.source_client_id != action.source_client_id))
                or target.type != "service" or target.id != action.service_id
                or action.reply_id != f"price_select:{action.offer_id}"
                or action.reply_id not in reply_ids):
            raise ValueError("d2_price_select_source_mismatch")


def _validate_price_detail_ui_actions(
    *, actions: tuple[D2PriceDetailUiAction, ...],
    replies: tuple[UiQuickReplyCandidate, ...],
    price: D2FrozenPriceBlock | None,
    details: tuple[D2FrozenPriceDetailBlock, ...],
) -> None:
    if not actions:
        return
    if price is None and not details:
        raise ValueError("d2_price_detail_action_without_offer_source")
    expected_ids = (
        tuple(row.offer_id for row in price.rows) if price is not None
        else tuple(row.offer_id for row in details[0].rows)
    )
    expected_services = (
        {row.service_id for row in price.rows} if price is not None
        else {row.service_id for row in details[0].rows}
    )
    if price is None and any(
        tuple(row.offer_id for row in block.rows) != expected_ids
        for block in details
    ):
        raise ValueError("d2_price_detail_action_ambiguous_offer_source")
    if len(expected_services) != 1:
        raise ValueError("d2_price_detail_action_mixed_service")
    action_ids = [action.reply_id for action in actions]
    reply_ids = [reply.reply_id for reply in replies if not reply.reply_id.startswith("price_select:")]
    if len(action_ids) != len(set(action_ids)) or set(action_ids) != set(reply_ids):
        raise ValueError("d2_price_detail_action_reply_mismatch")
    if any(
        action.offer_ids != expected_ids or action.service_id not in expected_services
        for action in actions
    ):
        raise ValueError("d2_price_detail_action_offer_mismatch")


class UiPlanCandidates(ResponsePlanModel):
    booking_form: bool = False
    lead_consent: LeadConsentPrompt | None = None
    quick_replies: tuple[UiQuickReplyCandidate, ...] = ()
    buttons: tuple[UiButtonCandidate, ...] = ()
    widget: UiWidgetCandidate | None = None
    video: UiVideoCandidate | None = None
    source_content_ref: NonBlankStr | None = None
    price_detail_actions: tuple[D2PriceDetailUiAction, ...] = ()
    price_select_actions: tuple[D2PriceSelectUiAction, ...] = ()


class D2PriceScopeDecision(ResponsePlanModel):
    source_request_id: NonBlankStr
    topic_id: NonBlankStr
    service_id: NonBlankStr | None = None
    brand_id: NonBlankStr | None = None
    applied_extent: Literal["one_tooth", "few_teeth", "full_arch"] | None = None
    reason: Literal["known_situation", "overview"]
    selected_offer_ids: tuple[NonBlankStr, ...]
    introduction_text: NonBlankStr | None = None
    unknown_extent_text: NonBlankStr | None = None
    volume_choices: tuple["D2PriceScopeChoice", ...] = ()

    @model_validator(mode="after")
    def _validate_scope_decision(self) -> Self:
        if self.reason == "known_situation" and self.applied_extent is None:
            raise ValueError("d2_scope_decision_extent_required")
        if self.reason == "overview" and self.applied_extent is not None:
            raise ValueError("d2_scope_decision_overview_extent_forbidden")
        if len(self.selected_offer_ids) != len(set(self.selected_offer_ids)):
            raise ValueError("d2_scope_decision_offer_duplicate")
        if len([item.candidate.reply_id for item in self.volume_choices]) != len(
            set(item.candidate.reply_id for item in self.volume_choices)
        ):
            raise ValueError("d2_scope_decision_choice_duplicate")
        return self


class D2PriceScopeChoice(ResponsePlanModel):
    extent: Literal["one_tooth", "few_teeth", "full_arch", "unknown"]
    candidate: UiQuickReplyCandidate


class D2SourceResult(ResponsePlanModel):
    """Tenant source actually used by an executor, never a model instruction."""
    source_ref: NonBlankStr
    outcome: Literal["answered", "excluded", "unavailable"]

    @model_validator(mode="after")
    def validate_source(self) -> Self:
        namespace, separator, identifier = self.source_ref.partition(":")
        if namespace not in {"brand_policy", "service_alternative", "policy", "fact"} or not separator or not identifier.strip() or identifier != identifier.strip():
            raise ValueError("d2_source_result_ref_invalid")
        return self


class D2ResolvedRequestPart(ResponsePlanModel):
    request_id: NonBlankStr
    kind: Literal["price", "price_detail", "content", "contact", "clinic_policy", "clarification", "reference", "price_clarification", "price_reference", "lead"]
    status: Literal["answered", "unavailable", "deferred"]
    failure_reason: D2PartFailureReason | None = None
    discussion_scope: DiscussionScope | None = None
    scope: ResponseScope
    service_id: NonBlankStr | None = None
    topic_id: NonBlankStr | None = None
    brand_id: NonBlankStr | None = None
    content_ref: NonBlankStr | None = None
    content_section_refs: tuple[NonBlankStr, ...] = ()
    content_publication: D2ContentPublication | None = None
    snapshot_fingerprint: NonBlankStr | None = None
    source_results: tuple[D2SourceResult, ...] = ()

    @model_validator(mode="after")
    def _validate_d2_part(self) -> Self:
        if self.kind in {"price", "price_detail", "contact", "clinic_policy"} and self.content_ref is not None:
            raise ValueError("d2_price_part_content_ref_forbidden")
        if self.kind in {"price", "price_detail", "contact", "clinic_policy"} and self.content_section_refs:
            raise ValueError("d2_price_part_section_refs_forbidden")
        if self.content_section_refs and self.content_ref is None:
            raise ValueError("d2_section_refs_require_content_ref")
        if len(self.content_section_refs) != len(set(self.content_section_refs)):
            raise ValueError("d2_section_refs_duplicate")
        if (
            self.kind == "content"
            and self.content_ref is None
            and self.content_publication not in {None, "model_prose"}
        ):
            raise ValueError("d2_content_part_content_ref_required")
        if self.status == "answered" and self.failure_reason is not None:
            raise ValueError("d2_answered_part_failure_reason_forbidden")
        if self.status == "deferred":
            if self.kind not in {"price", "clarification"}:
                raise ValueError("d2_deferred_part_kind_invalid")
            if self.failure_reason is not None:
                raise ValueError("d2_deferred_part_failure_reason_forbidden")
        if self.kind == "price" and self.status == "unavailable" and self.failure_reason not in {
            "d2_no_price_candidates", "d2_no_scope_price_candidates", "d2_operation_invalid",
        }:
            raise ValueError("d2_price_part_failure_reason_invalid")
        if self.kind == "content":
            if self.status == "answered" and self.content_ref is None:
                if self.content_publication != "model_prose":
                    raise ValueError("d2_content_part_publication_required")
            elif self.status == "answered" and self.content_publication != "model_prose":
                raise ValueError("d2_content_part_publication_required")
            if self.status == "unavailable" and self.content_publication is not None:
                raise ValueError("d2_content_part_unavailable_publication_forbidden")
            if self.status == "unavailable" and self.failure_reason not in {
                "d2_model_prose_empty",
                "d2_model_prose_money",
                "d2_model_prose_link",
                "d2_content_source_missing",
                "d2_operation_invalid",
            }:
                raise ValueError("d2_content_part_failure_reason_invalid")
            if self.status != "unavailable" and self.snapshot_fingerprint is None:
                raise ValueError("d2_content_part_snapshot_required")
        elif self.kind == "price_detail":
            if self.status == "unavailable":
                if self.failure_reason not in {
                    "d2_price_detail_context_ambiguous", "d2_no_price_candidates",
                    "d2_no_scope_price_candidates",
                    "d2_operation_invalid",
                }:
                    raise ValueError("d2_price_detail_part_failure_reason_invalid")
            elif self.status != "answered" or self.failure_reason is not None:
                raise ValueError("d2_price_detail_part_status_invalid")
            if self.content_publication is not None or self.snapshot_fingerprint is not None:
                raise ValueError("d2_exact_fact_part_content_provenance_forbidden")
        elif self.kind in {"contact", "clinic_policy"}:
            if not ((self.status == "answered" and self.failure_reason is None)
                    or (self.kind == "contact" and self.status == "unavailable"
                        and self.failure_reason == "d2_operation_invalid")):
                raise ValueError("d2_exact_fact_part_status_invalid")
            if self.content_publication is not None or self.snapshot_fingerprint is not None:
                raise ValueError("d2_exact_fact_part_content_provenance_forbidden")
        elif self.content_publication is not None or self.snapshot_fingerprint is not None:
            raise ValueError("d2_price_part_content_provenance_forbidden")
        if self.status == "unavailable":
            if self.failure_reason is None:
                raise ValueError("d2_unavailable_part_failure_reason_required")
        return self


def _validate_d2_part_result_shape(
    parts: tuple[D2ResolvedRequestPart, ...],
    failure_blocks: tuple[D2PartFailureBlock, ...],
    deferred_blocks: tuple[D2PartDeferredBlock, ...],
    result_status: D2ResultStatus | None,
    d2_price_block: D2FrozenPriceBlock | None,
    d2_price_detail_blocks: tuple[D2FrozenPriceDetailBlock, ...],
) -> None:
    if not parts:
        if failure_blocks or deferred_blocks or result_status is not None:
            raise ValueError("d2_part_result_without_parts")
        return
    if result_status is None:
        raise ValueError("d2_part_result_status_required")
    ids = [part.request_id for part in parts]
    if len(ids) != len(set(ids)):
        raise ValueError("d2_request_part_duplicate")
    price_parts = [part for part in parts if part.kind in {"price", "price_clarification", "price_reference"}]
    failure_ids = [block.request_id for block in failure_blocks]
    if len(failure_ids) != len(set(failure_ids)):
        raise ValueError("d2_part_failure_block_duplicate")
    unavailable_parts = [part for part in parts if part.status == "unavailable"]
    if len(failure_blocks) != len(unavailable_parts):
        raise ValueError("d2_part_failure_block_linkage_invalid")
    failures_by_request = {block.request_id: block for block in failure_blocks}
    for part in unavailable_parts:
        block = failures_by_request.get(part.request_id)
        if block is None or block.reason != part.failure_reason:
            raise ValueError("d2_part_failure_block_linkage_invalid")
    if any(block.request_id not in ids for block in failure_blocks):
        raise ValueError("d2_part_failure_block_linkage_invalid")
    deferred_parts = [part for part in parts if part.status == "deferred"]
    deferred_ids = [block.request_id for block in deferred_blocks]
    if len(deferred_ids) != len(set(deferred_ids)):
        raise ValueError("d2_part_deferred_block_duplicate")
    if deferred_ids != [part.request_id for part in deferred_parts]:
        raise ValueError("d2_part_deferred_block_linkage_invalid")
    if any(block.request_id not in ids for block in deferred_blocks):
        raise ValueError("d2_part_deferred_block_linkage_invalid")
    if price_parts:
        first_price_index = next(index for index, part in enumerate(parts) if part.kind in {"price", "price_clarification", "price_reference"})
        earlier_active_clarification = any(
            part.kind == "clarification" and part.status == "answered"
            for part in parts[:first_price_index]
        )
        if (parts[first_price_index].status == "deferred" and not earlier_active_clarification) or any(
            part.status != "deferred" and not (part.status == "unavailable" and part.failure_reason == "d2_operation_invalid")
            for part in parts[first_price_index + 1:] if part.kind in {"price", "price_clarification", "price_reference"}
        ):
            raise ValueError("d2_request_part_price_linkage_invalid")
        price_part = parts[first_price_index]
        if price_part.kind != "price" and d2_price_block is not None:
            raise ValueError("d2_request_part_price_linkage_invalid")
        if price_part.kind == "price" and price_part.status == "answered" and d2_price_block is None:
            raise ValueError("d2_request_part_price_linkage_invalid")
        if price_part.status in {"unavailable", "deferred"} and d2_price_block is not None:
            raise ValueError("d2_request_part_price_linkage_invalid")
        if price_part.status not in {"answered", "unavailable"} and not (
            price_part.status == "deferred" and earlier_active_clarification
        ):
            raise ValueError("d2_request_part_price_linkage_invalid")
    elif d2_price_block is not None:
        raise ValueError("d2_request_part_price_linkage_invalid")
    detail_parts = [part for part in parts if part.kind == "price_detail"]
    detail_by_id = {block.request_id: block for block in d2_price_detail_blocks}
    if len(detail_by_id) != len(d2_price_detail_blocks) or list(detail_by_id) != [
        part.request_id for part in detail_parts if part.status == "answered"
    ]:
        raise ValueError("d2_price_detail_part_linkage_invalid")
    if any(part.status not in {"answered", "unavailable"} for part in detail_parts):
        raise ValueError("d2_price_detail_part_linkage_invalid")
    expected_status: D2ResultStatus
    if not unavailable_parts and not deferred_parts:
        expected_status = "complete"
    elif len(unavailable_parts) == len(parts):
        expected_status = "failed"
    else:
        expected_status = "degraded"
    if result_status != expected_status:
        raise ValueError("d2_part_result_status_mismatch")


class PreComposerPlan(ResponsePlanModel):
    session_key: SessionKey
    context_strategy: ContextStrategy
    route_authority: RouteAuthority
    response_scope: ResponseScope
    selected_service_id: str | None = None
    active_session_service_id: str | None = None
    selected_topic_id: str | None = None
    history_turn_count: int = Field(default=0, ge=0)
    price_plan: PricePlan
    d2_price_block: D2FrozenPriceBlock | None = None
    d2_price_detail_blocks: tuple[D2FrozenPriceDetailBlock, ...] = ()
    d2_price_scope_decision: D2PriceScopeDecision | None = None
    d2_request_parts: tuple[D2ResolvedRequestPart, ...] = ()
    d2_part_failure_blocks: tuple[D2PartFailureBlock, ...] = ()
    d2_part_deferred_blocks: tuple[D2PartDeferredBlock, ...] = ()
    d2_contact_blocks: tuple[D2ContactFactBlock, ...] = ()
    d2_exact_text_blocks: tuple[D2ExactTextBlock, ...] = ()
    d2_policy_blocks: tuple[D2PolicyFactBlock, ...] = ()
    d2_canonical_contact: CanonicalContactCandidate | None = None
    d2_result_status: D2ResultStatus | None = None
    required_offer_conditions: UniqueRequiredOfferConditions = ()
    commercial_facts: UniqueCommercialFacts = ()
    promo_candidate_ids: UniquePromoCandidateIds = ()
    automatic_amplifier_candidate_ids: UniqueAmplifierCandidateIds = ()
    service_value_candidate: ServiceValueCandidate | None = None
    textual_cta_candidate: TextualCtaCandidate | None = None
    normal_caps: ResponseCaps = Field(default_factory=ResponseCaps)
    price_caps: ResponseCaps = Field(
        default_factory=lambda: ResponseCaps(
            max_service_value=0,
            max_promo=2,
            max_automatic_amplifiers=4,
        )
    )
    ui_candidates: UiPlanCandidates = Field(default_factory=UiPlanCandidates)
    transport_kind: TransportKind = "blocking"
    service_options_block: ServiceOptionsBlock | None = None
    authored_service_alternative_block: AuthoredServiceAlternativeBlock | None = None
    d2_commercial_owned: bool = False
    d2_commercial_promo_blocks: tuple[ResolvedFactBlock, ...] = ()
    d2_price_booster_block: D2CommercialPackageBlock | None = None
    d2_also_list_block: D2CommercialPackageBlock | None = None
    d2_compatibility_blocks: tuple[D2CompatibilityBlock, ...] = ()

    @model_validator(mode="after")
    def _validate_scope(self) -> Self:
        if self.selected_service_id is not None and not self.selected_service_id.strip():
            raise ValueError("selected_service_id_blank_forbidden")
        if (
            self.active_session_service_id is not None
            and not self.active_session_service_id.strip()
        ):
            raise ValueError("active_session_service_id_blank_forbidden")
        if self.selected_topic_id is not None and not self.selected_topic_id.strip():
            raise ValueError("selected_topic_id_blank_forbidden")
        if self.response_scope == "service":
            if self.selected_service_id is None:
                raise ValueError("service_scope_requires_selected_service_id")
        elif self.response_scope == "topic":
            if self.selected_topic_id is None:
                raise ValueError("topic_scope_requires_selected_topic_id")
            if self.selected_service_id is not None:
                raise ValueError("topic_scope_forbids_selected_service_id")
        elif self.response_scope == "clinic":
            if self.selected_service_id is not None:
                raise ValueError("clinic_scope_forbids_selected_service_id")
            if self.selected_topic_id is not None:
                raise ValueError("clinic_scope_forbids_selected_topic_id")
        elif self.response_scope == "mixed":
            if self.selected_service_id is not None or self.selected_topic_id is not None:
                raise ValueError("mixed_scope_forbids_selected_refs")
        return self

    @model_validator(mode="after")
    def _validate_caps(self) -> Self:
        normal = self.normal_caps
        if normal.max_service_value > 1:
            raise ValueError("normal_caps_max_service_value_exceeded")
        if normal.max_promo > 2:
            raise ValueError("normal_caps_max_promo_exceeded")
        if normal.max_automatic_amplifiers > 2:
            raise ValueError("normal_caps_max_amplifiers_exceeded")
        price = self.price_caps
        if price.max_service_value != 0:
            raise ValueError("price_caps_max_service_value_must_be_zero")
        if price.max_promo > 2:
            raise ValueError("price_caps_max_promo_exceeded")
        if price.max_automatic_amplifiers > 4:
            raise ValueError("price_caps_max_amplifiers_exceeded")
        if self.service_options_block is not None and self.authored_service_alternative_block is not None:
            raise ValueError("service_options_and_authored_alternative_conflict")
        if self.d2_price_block is not None and self.price_plan.kind != "none":
            raise ValueError("d2_price_block_conflicts_with_legacy_price_plan")
        _validate_d2_part_result_shape(
            self.d2_request_parts,
            self.d2_part_failure_blocks,
            self.d2_part_deferred_blocks,
            self.d2_result_status,
            self.d2_price_block,
            self.d2_price_detail_blocks,
        )
        _validate_price_detail_ui_actions(
            actions=self.ui_candidates.price_detail_actions,
            replies=self.ui_candidates.quick_replies,
            price=self.d2_price_block, details=self.d2_price_detail_blocks,
        )
        _validate_price_select_ui_actions(actions=self.ui_candidates.price_select_actions,
            replies=self.ui_candidates.quick_replies, price=self.d2_price_block)
        return self

    @property
    def client_id(self) -> str:
        return self.session_key.client_id


class ComposerResult(ResponsePlanModel):
    route: ResponseRoute
    mode: ResponseMode = "standard"
    patient_text: str | None = None
    requested_fact_ids: UniqueRequestedFactIds = ()
    information_blocks: tuple[InformationSourceBlock, ...] = ()
    d2_part_failure_blocks: tuple[D2PartFailureBlock, ...] = ()
    d2_part_deferred_blocks: tuple[D2PartDeferredBlock, ...] = ()
    visible_price_block: bool = False
    code_owned_answer: bool = False

    @model_validator(mode="after")
    def _validate_pair_and_invariants(self) -> Self:
        pair = (self.route, self.mode)
        if pair not in ALLOWED_ROUTE_MODE_PAIRS:
            raise ValueError("route_mode_conflict")
        if pair == ("ANSWER", "standard"):
            if (
                not (self.patient_text and self.patient_text.strip())
                and not self.information_blocks
                and not self.d2_part_failure_blocks
                and not self.d2_part_deferred_blocks
                and not self.visible_price_block
                and not self.code_owned_answer
            ):
                raise ValueError("answer_requires_patient_text")
        elif pair == ("ANSWER", "contacts"):
            if self.patient_text is not None:
                raise ValueError("contacts_requires_null_patient_text")
            if self.requested_fact_ids or self.information_blocks or self.d2_part_failure_blocks or self.d2_part_deferred_blocks or self.visible_price_block:
                raise ValueError("contacts_forbids_requested_facts")
        elif self.route == "ADMIN":
            if self.patient_text is not None:
                raise ValueError("admin_requires_null_patient_text")
            if self.requested_fact_ids or self.information_blocks or self.d2_part_failure_blocks or self.d2_part_deferred_blocks or self.visible_price_block:
                raise ValueError("admin_forbids_requested_facts")
        elif self.route == "CLARIFY":
            if not (self.patient_text and self.patient_text.strip()):
                raise ValueError("clarify_requires_patient_text")
            if self.requested_fact_ids or self.information_blocks or self.d2_part_failure_blocks or self.d2_part_deferred_blocks or self.visible_price_block:
                raise ValueError("clarify_forbids_requested_facts")
        return self


class ResolvedPriceBlock(ResponsePlanModel):
    source_client_id: NonBlankStr
    offer_ids: tuple[NonBlankStr, ...]
    display_text: NonBlankStr
    owner: ResolvedPriceOwner
    amount: int | None = Field(default=None, ge=0)
    currency: NonBlankStr | None = None
    billing_unit: NonBlankStr | None = None
    offer_rows: tuple[FrozenPriceOfferRow, ...] = ()

    @model_validator(mode="after")
    def _validate_offer_ids(self) -> Self:
        if not self.offer_ids:
            raise ValueError("price_block_requires_offer_ids")
        if len(self.offer_ids) != len(set(self.offer_ids)):
            raise ValueError("price_block_duplicate_offer_ids")
        if self.offer_rows:
            row_ids = [row.offer_id for row in self.offer_rows]
            if len(row_ids) != len(set(row_ids)):
                raise ValueError("price_block_offer_rows_duplicate")
            if row_ids != list(self.offer_ids):
                raise ValueError("price_block_offer_row_order_mismatch")
            for row in self.offer_rows:
                if row.source_client_id != self.source_client_id:
                    raise ValueError("price_block_offer_row_owner_mismatch")
        if len(self.offer_ids) == 1:
            if self.owner != "canonical_single":
                raise ValueError("single_price_invalid_owner")
            if self.amount is None or self.currency is None or self.billing_unit is None:
                raise ValueError("single_price_requires_amount_metadata")
            if self.offer_rows:
                row = self.offer_rows[0]
                if (
                    row.amount != self.amount
                    or row.currency != self.currency
                    or row.billing_unit != self.billing_unit
                ):
                    raise ValueError("price_block_single_row_metadata_mismatch")
            return self
        if not (2 <= len(self.offer_ids) <= 3):
            raise ValueError("multi_price_requires_two_or_three_offers")
        if self.owner != "canonical_multi":
            raise ValueError("multi_price_invalid_owner")
        if self.amount is not None or self.currency is not None or self.billing_unit is not None:
            raise ValueError("multi_price_forbids_amount_metadata")
        return self


class ResolvedFactBlock(ResponsePlanModel):
    fact_id: NonBlankStr
    display_text: NonBlankStr
    role: FactRole
    source_client_id: NonBlankStr


class D2CommercialPackageBlock(ResponsePlanModel):
    source_client_id: NonBlankStr
    package_id: NonBlankStr
    name: NonBlankStr
    body_text: NonBlankStr


class D2CompatibilityBlock(ResponsePlanModel):
    source_client_id: NonBlankStr
    group_id: NonBlankStr
    member_ids: tuple[NonBlankStr, ...]
    explanation_text: NonBlankStr

    @model_validator(mode="after")
    def _validate_members(self) -> Self:
        if len(self.member_ids) < 2:
            raise ValueError("d2_compatibility_too_small")
        if len(set(self.member_ids)) != len(self.member_ids):
            raise ValueError("d2_compatibility_duplicate_member")
        return self


class ResolvedServiceValueBlock(ResponsePlanModel):
    fact_id: NonBlankStr
    display_text: NonBlankStr
    source_client_id: NonBlankStr


class ResolvedTextualCtaBlock(ResponsePlanModel):
    source_client_id: NonBlankStr
    text: NonBlankStr


class ResolvedUiPlan(ResponsePlanModel):
    booking_form: bool = False
    lead_consent: LeadConsentPrompt | None = None
    quick_replies: tuple[UiQuickReplyCandidate, ...] = ()
    buttons: tuple[UiButtonCandidate, ...] = ()
    widget: UiWidgetCandidate | None = None
    video: UiVideoCandidate | None = None
    contact: CanonicalContactCandidate | None = None
    source_content_ref: NonBlankStr | None = None
    price_detail_actions: tuple[D2PriceDetailUiAction, ...] = ()
    price_select_actions: tuple[D2PriceSelectUiAction, ...] = ()


class FinalizedCommercialIds(ResponsePlanModel):
    requested_fact_ids: tuple[str, ...] = ()
    promo_fact_ids: tuple[str, ...] = ()
    amplifier_fact_ids: tuple[str, ...] = ()
    service_value_ids: tuple[str, ...] = ()
    price_offer_ids: tuple[str, ...] = ()
    required_offer_condition_ids: tuple[str, ...] = ()
    shown_service_option_ids: tuple[str, ...] = ()


class ResponseSessionDelta(ResponsePlanModel):
    session_key: SessionKey
    active_service_id: str | None = None
    active_topic_id: str | None = None
    shown_requested_fact_ids: tuple[str, ...] = ()
    shown_promo_ids: tuple[str, ...] = ()
    shown_amplifier_ids: tuple[str, ...] = ()
    shown_service_value_ids: tuple[str, ...] = ()
    shown_price_offer_ids: tuple[str, ...] = ()
    shown_required_offer_condition_ids: tuple[str, ...] = ()
    shown_service_option_ids: tuple[str, ...] = ()
    terminal_state: TerminalState = "none"
    clarify_pending: bool = False


def _assert_no_commerce(plan: ResolvedResponsePlan) -> None:
    if plan.price_block is not None:
        raise ValueError("terminal_plan_forbids_price_block")
    if plan.d2_price_block is not None:
        raise ValueError("terminal_plan_forbids_d2_price_block")
    if bool(plan.d2_price_detail_blocks):
        raise ValueError("terminal_plan_forbids_d2_price_detail_blocks")
    if plan.information_blocks:
        raise ValueError("terminal_plan_forbids_information_blocks")
    if plan.required_offer_conditions:
        raise ValueError("terminal_plan_forbids_required_conditions")
    if plan.requested_fact_blocks:
        raise ValueError("terminal_plan_forbids_requested_facts")
    if plan.service_value_block is not None:
        raise ValueError("terminal_plan_forbids_service_value")
    if plan.promo_blocks:
        raise ValueError("terminal_plan_forbids_promo")
    if plan.automatic_amplifier_blocks:
        raise ValueError("terminal_plan_forbids_amplifiers")
    if plan.textual_cta_block is not None:
        raise ValueError("terminal_plan_forbids_textual_cta")
    if plan.service_options_block is not None:
        raise ValueError("terminal_plan_forbids_service_options")
    if plan.authored_service_alternative_block is not None:
        raise ValueError("terminal_plan_forbids_authored_alternative")
    if plan.d2_price_booster_block is not None or plan.d2_also_list_block is not None or plan.d2_compatibility_blocks:
        raise ValueError("terminal_plan_forbids_d2_commercial")
    finalized = plan.finalized_commercial_ids
    if any(
        (
            finalized.requested_fact_ids,
            finalized.promo_fact_ids,
            finalized.amplifier_fact_ids,
            finalized.service_value_ids,
            finalized.price_offer_ids,
            finalized.required_offer_condition_ids,
            finalized.shown_service_option_ids,
        )
    ):
        raise ValueError("terminal_plan_forbids_finalized_commercial_ids")
    delta = plan.session_delta
    if any(
        (
            delta.shown_requested_fact_ids,
            delta.shown_promo_ids,
            delta.shown_amplifier_ids,
            delta.shown_service_value_ids,
            delta.shown_price_offer_ids,
            delta.shown_required_offer_condition_ids,
            delta.shown_service_option_ids,
        )
    ):
        raise ValueError("terminal_plan_forbids_session_shown_ids")


def _validate_fact_role_uniqueness(plan: ResolvedResponsePlan) -> None:
    groups = {
        "requested": tuple(block.fact_id for block in plan.requested_fact_blocks) + tuple(i for b in plan.d2_exact_text_blocks for i in b.requested_fact_ids),
        "service_value": (
            (plan.service_value_block.fact_id,) if plan.service_value_block is not None else ()
        ),
        "promo": tuple(block.fact_id for block in plan.promo_blocks) + tuple(i for b in plan.d2_exact_text_blocks for i in b.promo_fact_ids),
        "amplifier": tuple(block.fact_id for block in plan.automatic_amplifier_blocks),
    }
    for name, ids in groups.items():
        if len(ids) != len(set(ids)):
            raise ValueError(f"{name}_fact_ids_not_unique")
    seen: set[str] = set()
    for name, ids in groups.items():
        for fact_id in ids:
            if fact_id in seen:
                raise ValueError("visible_fact_id_role_conflict")
            seen.add(fact_id)


def _finalized_shown_service_option_ids(plan: ResolvedResponsePlan) -> tuple[str, ...]:
    if plan.authored_service_alternative_block is not None:
        return tuple(option.service_id for option in plan.authored_service_alternative_block.options)
    if plan.service_options_block is not None:
        return tuple(option.service_id for option in plan.service_options_block.options)
    return ()


def _validate_finalized_ids(plan: ResolvedResponsePlan) -> None:
    finalized = plan.finalized_commercial_ids
    if finalized.requested_fact_ids != tuple(block.fact_id for block in plan.requested_fact_blocks) + tuple(i for b in plan.d2_exact_text_blocks for i in b.requested_fact_ids):
        raise ValueError("finalized_requested_fact_ids_mismatch")
    if finalized.promo_fact_ids != tuple(block.fact_id for block in plan.promo_blocks) + tuple(i for b in plan.d2_exact_text_blocks for i in b.promo_fact_ids):
        raise ValueError("finalized_promo_fact_ids_mismatch")
    if finalized.amplifier_fact_ids != tuple(
        block.fact_id for block in plan.automatic_amplifier_blocks
    ):
        raise ValueError("finalized_amplifier_fact_ids_mismatch")
    if finalized.service_value_ids != (
        (plan.service_value_block.fact_id,) if plan.service_value_block is not None else ()
    ):
        raise ValueError("finalized_service_value_ids_mismatch")
    expected_price_ids = (
        tuple(plan.price_block.offer_ids)
        if plan.price_block is not None
        else (
            tuple(row.offer_id for row in plan.d2_price_block.rows)
            if plan.d2_price_block is not None
            else ()
        )
    )
    if finalized.price_offer_ids != expected_price_ids:
        raise ValueError("finalized_price_offer_ids_mismatch")
    if finalized.required_offer_condition_ids != tuple(
        block.condition_id for block in plan.required_offer_conditions
    ):
        raise ValueError("finalized_required_condition_ids_mismatch")
    if finalized.shown_service_option_ids != _finalized_shown_service_option_ids(plan):
        raise ValueError("finalized_service_option_ids_mismatch")
    if plan.price_block is None and finalized.required_offer_condition_ids:
        raise ValueError("finalized_condition_ids_without_price_block")


def _validate_session_delta_ids(plan: ResolvedResponsePlan) -> None:
    finalized = plan.finalized_commercial_ids
    delta = plan.session_delta
    if delta.shown_requested_fact_ids != finalized.requested_fact_ids:
        raise ValueError("session_requested_fact_ids_mismatch")
    if delta.shown_promo_ids != finalized.promo_fact_ids:
        raise ValueError("session_promo_ids_mismatch")
    if delta.shown_amplifier_ids != finalized.amplifier_fact_ids:
        raise ValueError("session_amplifier_ids_mismatch")
    if delta.shown_service_value_ids != finalized.service_value_ids:
        raise ValueError("session_service_value_ids_mismatch")
    if delta.shown_price_offer_ids != finalized.price_offer_ids:
        raise ValueError("session_price_offer_ids_mismatch")
    if delta.shown_required_offer_condition_ids != finalized.required_offer_condition_ids:
        raise ValueError("session_required_condition_ids_mismatch")
    if delta.shown_service_option_ids != finalized.shown_service_option_ids:
        raise ValueError("session_service_option_ids_mismatch")


def _validate_session_scope(plan: ResolvedResponsePlan) -> None:
    delta = plan.session_delta
    if plan.response_scope == "service":
        if delta.active_service_id is None or not delta.active_service_id.strip():
            raise ValueError("service_scope_requires_active_service_id")
    elif plan.response_scope == "topic":
        if delta.active_service_id is not None:
            raise ValueError("topic_scope_forbids_active_service_id")
        if delta.active_topic_id is None or not delta.active_topic_id.strip():
            raise ValueError("topic_scope_requires_active_topic_id")
    elif plan.response_scope == "clinic":
        if delta.active_service_id is not None:
            raise ValueError("clinic_scope_forbids_active_service_id")
        if delta.active_topic_id is not None:
            raise ValueError("clinic_scope_forbids_active_topic_id")
    elif plan.response_scope == "mixed":
        if delta.active_service_id is not None or delta.active_topic_id is not None:
            raise ValueError("mixed_scope_forbids_active_refs")


def _validate_d2_request_parts(plan: ResolvedResponsePlan) -> None:
    parts = plan.d2_request_parts
    _validate_d2_part_result_shape(
        parts,
        plan.d2_part_failure_blocks,
        plan.d2_part_deferred_blocks,
        plan.d2_result_status,
        plan.d2_price_block,
        plan.d2_price_detail_blocks,
    )
    if not parts:
        if plan.d2_price_block is not None or bool(plan.d2_price_detail_blocks) or plan.information_blocks:
            raise ValueError("d2_request_parts_required")
        return
    block_ids = [block.request_id for block in plan.information_blocks]
    if len(block_ids) != len(set(block_ids)):
        raise ValueError("d2_request_part_content_block_duplicate")
    content_by_request = {block.request_id: block for block in plan.information_blocks}
    exact_by_id = {b.request_id: b for b in plan.d2_exact_text_blocks}
    # A price-reference decision may be explained by final model prose. Its
    # provenance stays in parts; it does not require a second authored paragraph.
    prose_explains_reference = any(p.kind == "content" and p.status == "answered"
                                  and p.request_id in content_by_request for p in parts)
    exact_parts = [p for p in parts if p.kind in {"clarification", "reference", "price_clarification", "price_reference", "lead"}
                   and p.status == "answered" and not (
                       p.kind == "price_reference" and p.request_id not in exact_by_id
                       and prose_explains_reference)]
    if len(exact_by_id) != len(plan.d2_exact_text_blocks) or {p.request_id for p in exact_parts} != set(exact_by_id):
        raise ValueError("d2_exact_text_linkage_invalid")
    for part in exact_parts:
        block = exact_by_id[part.request_id]
        if part.status != "answered":
            raise ValueError("d2_exact_text_status_invalid")
        if block.requested_fact_ids or block.promo_fact_ids:
            raise ValueError("d2_exact_fact_provenance_invalid")

    contact_ids = [block.request_id for block in plan.d2_contact_blocks]
    if len(contact_ids) != len(set(contact_ids)):
        raise ValueError("d2_request_part_contact_block_duplicate")
    contact_by_request = {block.request_id: block for block in plan.d2_contact_blocks}
    policy_ids = [block.request_id for block in plan.d2_policy_blocks]
    if len(policy_ids) != len(set(policy_ids)):
        raise ValueError("d2_request_part_policy_block_duplicate")
    policy_by_request = {block.request_id: block for block in plan.d2_policy_blocks}
    published_content_parts = [
        part for part in parts
        if part.kind == "content" and part.status == "answered"
    ]
    if len(published_content_parts) != len(content_by_request):
        raise ValueError("d2_request_part_content_linkage_invalid")
    for part in published_content_parts:
        block = content_by_request.get(part.request_id)
        if (
            block is None
            or block.content_ref != part.content_ref
            or block.source_section_refs != part.content_section_refs
            or block.publication != part.content_publication
            or block.snapshot_fingerprint != part.snapshot_fingerprint
            or block.replacement_reason != part.failure_reason
        ):
            raise ValueError("d2_request_part_content_linkage_invalid")
    contact_parts = [part for part in parts if part.kind == "contact" and part.status == "answered"]
    if len(contact_parts) != len(contact_by_request):
        raise ValueError("d2_request_part_contact_linkage_invalid")
    for part in contact_parts:
        block = contact_by_request.get(part.request_id)
        if block is None or block.source_client_id != plan.session_delta.session_key.client_id:
            raise ValueError("d2_request_part_contact_linkage_invalid")
    policy_parts = [part for part in parts if part.kind == "clinic_policy"]
    if len(policy_parts) != len(policy_by_request):
        raise ValueError("d2_request_part_policy_linkage_invalid")
    for part in policy_parts:
        block = policy_by_request.get(part.request_id)
        if block is None or block.source_client_id != plan.session_delta.session_key.client_id:
            raise ValueError("d2_request_part_policy_linkage_invalid")


def _validate_terminal_state(plan: ResolvedResponsePlan) -> None:
    pair = (plan.route, plan.mode)
    expected_state, expected_clarify = EXPECTED_TERMINAL_STATE[pair]
    delta = plan.session_delta
    if delta.terminal_state != expected_state:
        raise ValueError("session_terminal_state_mismatch")
    if delta.clarify_pending != expected_clarify:
        raise ValueError("session_clarify_pending_mismatch")


def _validate_condition_offer_linkage(plan: ResolvedResponsePlan) -> None:
    if plan.price_block is None:
        if plan.required_offer_conditions:
            raise ValueError("conditions_require_price_block")
        return
    allowed_offer_ids = set(plan.price_block.offer_ids)
    for block in plan.required_offer_conditions:
        if block.entries:
            for entry in block.entries:
                if entry.offer_id not in allowed_offer_ids:
                    raise ValueError("condition_entry_offer_not_in_price_block")
        elif block.display_text:
            if len(allowed_offer_ids) != 1 and not block.applies_to_all_offers:
                raise ValueError("legacy_multi_condition_ambiguous")


def _validate_block_roles(plan: ResolvedResponsePlan) -> None:
    for block in plan.requested_fact_blocks:
        if block.role != "requested_fact":
            raise ValueError("requested_block_wrong_role")
    for block in plan.promo_blocks:
        if block.role != "promo":
            raise ValueError("promo_block_wrong_role")
    for block in plan.automatic_amplifier_blocks:
        if block.role != "automatic_amplifier":
            raise ValueError("amplifier_block_wrong_role")


def _validate_resolved_client_ownership(plan: ResolvedResponsePlan) -> None:
    client_id = plan.session_delta.session_key.client_id

    def _check(item: object) -> None:
        source_client_id = getattr(item, "source_client_id", None)
        if source_client_id != client_id:
            raise ValueError("client_source_mismatch")

    if plan.price_block is not None:
        _check(plan.price_block)
    if plan.d2_price_block is not None:
        _check(plan.d2_price_block)
        for row in plan.d2_price_block.rows:
            _check(row)
    for detail in plan.d2_price_detail_blocks:
        _check(detail)
        for row in detail.rows:
            _check(row)
    for block in plan.d2_part_failure_blocks:
        _check(block)
    for block in plan.d2_part_deferred_blocks:
        _check(block)
    for block in (*plan.d2_contact_blocks, *plan.d2_exact_text_blocks):
        _check(block)
    for block in plan.d2_policy_blocks:
        _check(block)
    if plan.d2_canonical_contact is not None:
        _check(plan.d2_canonical_contact)
    for block in plan.information_blocks:
        _check(block)
    for condition in plan.required_offer_conditions:
        _check(condition)
    for block in plan.requested_fact_blocks:
        _check(block)
    if plan.service_value_block is not None:
        _check(plan.service_value_block)
    for block in plan.promo_blocks:
        _check(block)
    for block in plan.automatic_amplifier_blocks:
        _check(block)
    if plan.textual_cta_block is not None:
        _check(plan.textual_cta_block)
    if plan.service_options_block is not None:
        _check(plan.service_options_block)
    if plan.authored_service_alternative_block is not None:
        _check(plan.authored_service_alternative_block)
    if plan.d2_price_booster_block is not None:
        _check(plan.d2_price_booster_block)
    if plan.d2_also_list_block is not None:
        _check(plan.d2_also_list_block)
    for block in plan.d2_compatibility_blocks:
        _check(block)
    ui = plan.ui_plan
    for item in ui.quick_replies:
        _check(item)
    for action in ui.price_detail_actions:
        _check(action)
        if action.reply_id not in {item.reply_id for item in ui.quick_replies}:
            raise ValueError("d2_price_detail_action_reply_missing")
    for action in ui.price_select_actions:
        _check(action)
    for item in ui.buttons:
        _check(item)
    if ui.widget is not None:
        _check(ui.widget)
    if ui.video is not None:
        _check(ui.video)
    if ui.contact is not None:
        _check(ui.contact)


class ResolvedResponsePlan(ResponsePlanModel):
    # Presentation only; never used for routing, policy, prices or lead state.
    attribution_kind: Literal["content", "lead", "plain"] = "plain"
    route: ResponseRoute
    mode: ResponseMode
    context_strategy: ContextStrategy
    response_scope: ResponseScope
    transport_kind: TransportKind
    patient_text: str | None = None
    terminal_text: str | None = None
    price_block: ResolvedPriceBlock | None = None
    d2_price_block: D2FrozenPriceBlock | None = None
    d2_price_detail_blocks: tuple[D2FrozenPriceDetailBlock, ...] = ()
    d2_price_scope_decision: D2PriceScopeDecision | None = None
    d2_request_parts: tuple[D2ResolvedRequestPart, ...] = ()
    d2_part_failure_blocks: tuple[D2PartFailureBlock, ...] = ()
    d2_part_deferred_blocks: tuple[D2PartDeferredBlock, ...] = ()
    d2_contact_blocks: tuple[D2ContactFactBlock, ...] = ()
    d2_exact_text_blocks: tuple[D2ExactTextBlock, ...] = ()
    d2_policy_blocks: tuple[D2PolicyFactBlock, ...] = ()
    d2_canonical_contact: CanonicalContactCandidate | None = None
    d2_result_status: D2ResultStatus | None = None
    information_blocks: tuple[InformationSourceBlock, ...] = ()
    required_offer_conditions: tuple[RequiredOfferConditionBlock, ...] = ()
    requested_fact_blocks: tuple[ResolvedFactBlock, ...] = ()
    service_value_block: ResolvedServiceValueBlock | None = None
    promo_blocks: tuple[ResolvedFactBlock, ...] = ()
    automatic_amplifier_blocks: tuple[ResolvedFactBlock, ...] = ()
    d2_price_booster_block: D2CommercialPackageBlock | None = None
    d2_also_list_block: D2CommercialPackageBlock | None = None
    d2_compatibility_blocks: tuple[D2CompatibilityBlock, ...] = ()
    textual_cta_block: ResolvedTextualCtaBlock | None = None
    service_options_block: ServiceOptionsBlock | None = None
    authored_service_alternative_block: AuthoredServiceAlternativeBlock | None = None
    ui_plan: ResolvedUiPlan
    diagnostics: tuple[PlanDiagnostic, ...] = ()
    finalized_commercial_ids: FinalizedCommercialIds
    session_delta: ResponseSessionDelta

    @property
    def is_price_answer(self) -> bool:
        return self.price_block is not None or self.d2_price_block is not None

    @model_validator(mode="after")
    def _validate_consistency(self) -> Self:
        pair = (self.route, self.mode)
        if pair not in ALLOWED_ROUTE_MODE_PAIRS:
            raise ValueError("route_mode_conflict")

        if pair == ("ANSWER", "standard"):
            if (
                not (self.patient_text and self.patient_text.strip())
                and not self.information_blocks
                and not self.is_price_answer
                and not self.d2_price_detail_blocks
                and not self.d2_part_failure_blocks
                and not self.d2_part_deferred_blocks
                and not self.promo_blocks
                and not self.requested_fact_blocks
                and self.authored_service_alternative_block is None
                and not self.d2_contact_blocks
                and not self.d2_policy_blocks
                and not self.d2_exact_text_blocks
            ):
                raise ValueError("answer_requires_patient_text")
            if self.terminal_text is not None:
                raise ValueError("answer_standard_forbids_terminal_text")
        elif pair == ("ANSWER", "contacts"):
            if self.patient_text is not None:
                raise ValueError("contacts_requires_null_patient_text")
            if not (self.terminal_text and self.terminal_text.strip()):
                raise ValueError("contacts_requires_terminal_text")
            _assert_no_commerce(self)
        elif pair[0] == "ADMIN":
            if self.patient_text is not None:
                raise ValueError("admin_requires_null_patient_text")
            if not (self.terminal_text and self.terminal_text.strip()):
                raise ValueError("admin_requires_terminal_text")
            _assert_no_commerce(self)
        elif pair == ("CLARIFY", "standard"):
            if not (self.patient_text and self.patient_text.strip()):
                raise ValueError("clarify_requires_patient_text")
            if self.terminal_text is not None:
                raise ValueError("clarify_forbids_terminal_text")
            _assert_no_commerce(self)

        if self.price_block is not None and self.d2_price_block is not None:
            raise ValueError("legacy_and_d2_price_block_conflict")
        if self.required_offer_conditions and self.price_block is None:
            raise ValueError("conditions_require_price_block")

        if self.service_options_block is not None and self.is_price_answer:
            raise ValueError("service_options_forbidden_with_price_block")
        if self.authored_service_alternative_block is not None:
            if self.service_options_block is not None:
                raise ValueError("authored_alternative_and_service_options_conflict")
            if self.is_price_answer:
                raise ValueError("authored_alternative_forbidden_with_price_block")

        if self.required_offer_conditions:
            condition_ids = [block.condition_id for block in self.required_offer_conditions]
            if len(condition_ids) != len(set(condition_ids)):
                raise ValueError("required_condition_ids_not_unique")
            _validate_condition_offer_linkage(self)

        _validate_fact_role_uniqueness(self)
        _validate_block_roles(self)
        _validate_finalized_ids(self)
        _validate_session_delta_ids(self)
        _validate_session_scope(self)
        _validate_d2_request_parts(self)
        _validate_terminal_state(self)
        _validate_resolved_client_ownership(self)
        _validate_price_detail_ui_actions(
            actions=self.ui_plan.price_detail_actions,
            replies=self.ui_plan.quick_replies,
            price=self.d2_price_block, details=self.d2_price_detail_blocks,
        )
        _validate_price_select_ui_actions(actions=self.ui_plan.price_select_actions,
            replies=self.ui_plan.quick_replies, price=self.d2_price_block)
        return self


class ResponseUIProjection(ResponsePlanModel):
    booking_form: bool = False
    lead_consent: LeadConsentPrompt | None = None
    composer_input_mode: Literal["text", "phone"] = "text"
    quick_replies: tuple[UiQuickReplyCandidate, ...] = ()
    buttons: tuple[UiButtonCandidate, ...] = ()
    widget: UiWidgetCandidate | None = None
    video: UiVideoCandidate | None = None
    contact: CanonicalContactCandidate | None = None
    projected_commercial_ids: FinalizedCommercialIds
    transport_kind: TransportKind = "blocking"
    body_parts: tuple["ResponseTextPart | ResponsePriceCardPart", ...] = ()


class ResponseTextPart(ResponsePlanModel):
    kind: Literal["text"] = "text"
    text: NonBlankStr
    price_owned: bool = False
    price_section: Literal["conditions", "promotion", "compatibility", "benefits", "consultation"] | None = None


class ResponsePriceCardPart(ResponsePlanModel):
    kind: Literal["price_card"] = "price_card"
    price: D2FrozenPriceBlock
    choices: tuple[UiQuickReplyCandidate, ...] = ()
    service_choices: tuple[UiQuickReplyCandidate, ...] = ()
    overview: D2PriceScopeDecision | None = None


class ResponsePlanContractError(ValueError):
    """Typed contract error for invalid plan/composer combinations."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)
