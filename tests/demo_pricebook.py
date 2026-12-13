"""Helpers for tests that edit a single offer in a temporary pack."""
import json
from pathlib import Path

from core.response_schema_loader import _offer_rows


def authored_offer(folder: Path, offer_id: str) -> dict:
    file = folder / (offer_id + ".json")
    if not file.exists():
        file = folder / (offer_id.split(".")[0] + ".json")
    rows = _offer_rows(file.read_text(encoding="utf-8"), file)
    return next(row for row in rows if row["offer_id"] == offer_id)


def separate_variant(folder: Path, offer_id: str) -> Path:
    """Give one brand different terms in a copied test pack."""
    assert not folder.resolve().is_relative_to(Path(__file__).resolve().parents[1] / "clients")
    path = folder / (offer_id.split(".")[0] + ".json")
    offer = authored_offer(folder, offer_id)
    group = json.loads(path.read_text(encoding="utf-8"))
    group["variants"] = [v for v in group["variants"] if v["offer_id"] != offer_id]
    path.write_text(json.dumps(group, ensure_ascii=False), encoding="utf-8")
    single = folder / (offer_id + ".json")
    single.write_text(json.dumps(offer, ensure_ascii=False), encoding="utf-8")
    return single
