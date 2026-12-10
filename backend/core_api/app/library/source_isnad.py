"""Verbatim Arabic spans marked by the published Sanadset annotations.

Do not infer a chain for unmatched, changed, or ambiguous text. This source
does not replace the existing curated narrator graph or any scholar's grades.
"""
import hashlib
import json
from functools import lru_cache
from pathlib import Path

INDEX = Path(__file__).resolve().parent / "data" / "edition_sanad_index.json"


@lru_cache(maxsize=1)
def _index() -> dict:
    return json.loads(INDEX.read_text(encoding="utf-8"))


def edition_isnad(hadith_id: str, source_text: str) -> dict:
    doc = _index()
    row = doc["records"].get(hadith_id)
    if row is None:
        return {}
    sha, left, right, source_number = row
    if not 0 <= left < right <= len(source_text):
        return {}
    if hashlib.sha256(source_text.encode("utf-8")).hexdigest() != sha:
        return {}
    return {
        "isnad_ar": source_text[left:right],
        "isnad_reference_url": doc["url"],
        "isnad_reference_label": f"{doc['source']} · source record {source_number}",
    }
