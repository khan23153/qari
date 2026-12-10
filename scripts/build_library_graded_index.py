#!/usr/bin/env python3
"""Index attributed weakness/fabrication assessments from app-source editions."""
import argparse
import json
import re
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("editions", type=Path)
p.add_argument("output", type=Path)
args = p.parse_args()
SLUGS = ("abudawud", "tirmidhi", "nasai", "ibnmajah", "malik")
def category(grade):
    x = grade.strip().casefold().replace("'", "").replace("’", "")
    if x in {"mawdu", "fabricated"}:
        return "mawdu"
    if "," not in x and all(w in {"daif", "very", "isnaad", "sanad", "mauquf", "muquf", "maqtu", "munkar", "shadh"} for w in x.split()):
        if "daif" in x.split() or x in {"munkar", "shadh"}:
            return "daif"
    return None

out = {}
for slug in SLUGS:
    current = json.loads((args.editions / f"{slug}-edition.json").read_text())
    for h in current["hadiths"]:
        grades = [g for g in h["grades"] if g.get("name") and g.get("grade")]
        categories = {category(g["grade"]) for g in grades} - {None}
        if not categories:
            continue
        ident = f"{slug}:{h['hadithnumber']}"
        assert ident not in out
        text = " ".join(h["text"].split())
        preview = text if len(text) <= 190 else text[:190].rsplit(" ",1)[0] + "…"
        out[ident] = {"book": h["reference"]["book"], "preview": preview,
                      "categories": sorted(categories), "grades": grades}
args.output.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
print(len(out), "records;", sum("mawdu" in x["categories"] for x in out.values()), "with a fabrication assessment")
