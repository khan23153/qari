#!/usr/bin/env python3
"""Derive an exact-edition index of published Sanadset v5 markup, not an isnad parser.

Inputs (not shipped): the three parquet conversions of Sanadset v5 plus the
seven Arabic edition JSON files already used by Safha's live library. No names,
grades, guessed boundaries, or copied hadith text are output. The offsets point
into the app's existing Arabic source, and are protected by its SHA-256 hash.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import unicodedata
from pathlib import Path

BOOKS = {
    "صحيح البخاري": "bukhari",
    "صحيح مسلم": "muslim",
    "سنن ابن ماجه": "ibnmajah",
    "سنن أبي داود": "abudawud",
    "جامع الترمذي": "tirmidhi",
    "سنن النسائى الصغرى": "nasai",
    "موطأ مالك رواية يحيى الليثي": "malik",
}
TAG = re.compile(r"</?(?:SANAD|MATN|NAR|IDF)>")
SPAN = re.compile(
    r"(?P<before>[^<>]*)<SANAD>(?P<sanad>(?:[^<>]|</?(?:NAR|IDF)>)*)</SANAD>"
    r"(?P<between>[^<>]*)<MATN>(?P<matn>(?:[^<>]|</?(?:NAR|IDF)>)*)</MATN>(?P<after>[^<>]*)"
)


def words(raw: str) -> tuple[tuple[str, ...], list[tuple[int, int]]]:
    # Retain word boundaries and every base letter. Only punctuation and
    # formatting may differ; do not normalize hamza, alif maqsura, or spelling.
    out, offsets = [], []
    current = []
    start = end = 0
    for i, c in enumerate(raw):
        category = unicodedata.category(c)
        if c == "\u0640" or category[0] == "M" or category == "Cf":
            if current:
                end = i + 1
            continue
        if category[0] in "LN":
            if not current:
                start = i
            current.append(c)
            end = i + 1
        elif current:
            out.append("".join(current))
            offsets.append((start, end))
            current = []
    if current:
        out.append("".join(current))
        offsets.append((start, end))
    return tuple(out), offsets


def balanced_markup(text: str) -> bool:
    stack = []
    for token in TAG.findall(text):
        if token.startswith("</"):
            if not stack or stack.pop() != token[2:-1]:
                return False
        else:
            stack.append(token[1:-1])
    return not stack


def match_offsets(tagged: str, current: str) -> tuple[int, int] | None:
    parts = SPAN.fullmatch(tagged)
    if parts is None or not balanced_markup(tagged):
        return None
    text, raw_offsets = words(current)
    if not text or text != words(TAG.sub("", tagged))[0]:
        return None
    before = words(parts["before"])[0]
    sanad = words(TAG.sub("", parts["sanad"]))[0]
    matn = words(TAG.sub("", parts["matn"]))[0]
    if not sanad or not matn or "<NAR>" not in parts["sanad"]:
        return None
    # Map back to the current edition's exact text, not copied narrator names.
    left = raw_offsets[len(before)][0]
    right = raw_offsets[len(before) + len(sanad) - 1][1]
    return (left, right) if words(current[left:right])[0] == sanad else None


def main():
    import pyarrow.parquet as pq

    p = argparse.ArgumentParser()
    p.add_argument("evidence", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    root = args.evidence
    editions = {}
    for slug in BOOKS.values():
        rows = json.loads((root / f"{slug}-edition.json").read_text())["hadiths"]
        editions[slug] = {r["hadithnumber"]: r["text"] for r in rows}
        if len(editions[slug]) != len(rows):
            raise RuntimeError(f"duplicate number in {slug}")
    # Numbering differs across editions; match a unique complete text within
    # the same named collection. Repeated text at multiple app or source
    # references is ambiguous and deliberately never receives an excerpt.
    clean = {}
    for slug, edition in editions.items():
        keys = collections.defaultdict(list)
        for number, text in edition.items():
            keys[words(text)[0]].append(number)
        clean[slug] = keys
    outcomes, rejected, source_seen = {}, set(), {}
    cross_number_matches = set()
    paired = collections.Counter()
    files = sorted(root.glob("sanad-[0-9].parquet"))
    assert len(files) == 3
    for file in files:
        table = pq.read_table(file, columns=["Book", "Num_hadith", "Hadith"],
                              filters=[("Book", "in", list(BOOKS))])
        for row in table.to_pylist():
            slug = BOOKS[row["Book"]]
            tagged = row["Hadith"]
            matches = clean[slug].get(words(TAG.sub("", tagged))[0], [])
            if len(matches) != 1:
                continue
            number = matches[0]
            key = f"{slug}:{number}"
            current = editions[slug][number]
            source_number = row["Num_hadith"]
            if key in source_seen and source_seen[key] != source_number:
                rejected.add(key)
            source_seen[key] = source_number
            offsets = match_offsets(tagged, current)
            if not offsets:
                continue
            if source_number != number:
                cross_number_matches.add(key)
            item = [hashlib.sha256(current.encode("utf-8")).hexdigest(), *offsets,
                    source_number]
            v = outcomes.setdefault(key, item)
            if v != item:
                rejected.add(key)
    for key in rejected:
        outcomes.pop(key, None)
    for key in outcomes:
        paired[key.split(":")[0]] += 1
    doc = {
        "source": "Sanadset 650K v5 (Mghari, Bouras, El Hibaoui; CC BY 4.0)",
        "url": "https://doi.org/10.17632/5xth87zwb5.5",
        "counts": dict(sorted(paired.items())),
        "conflicting_entries_excluded": len(rejected),
        "records_matched_by_complete_text_with_different_number": len(set(outcomes) & cross_number_matches),
        "records": outcomes,
    }
    args.output.write_text(json.dumps(doc, sort_keys=True, separators=(",", ":")) + "\n")
    print(doc["counts"], "total", len(outcomes), "conflicts", len(rejected))


if __name__ == "__main__":
    main()
