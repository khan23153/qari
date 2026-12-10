import hashlib
import importlib.util
from pathlib import Path

from app.library import source_isnad

_SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "build_library_source_isnad.py"
_spec = importlib.util.spec_from_file_location("build_library_source_isnad", _SCRIPT)
assert _spec and _spec.loader
builder = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(builder)


def test_uses_only_the_exact_labelled_span_and_preserves_lent_original_words():
    tagged = "حدثنا <SANAD><NAR>زيد</NAR> عن <NAR>عمرو</NAR></SANAD> <MATN>هذا الخبر</MATN>"
    source = "حَدَّثَنَا زَيْدٌ، عَنْ عَمْرٍو. هَذَا الْخَبَرُ"
    left, right = builder.match_offsets(tagged, source)
    assert source[left:right] == "زَيْدٌ، عَنْ عَمْرٍو"
    assert builder.match_offsets(tagged, source.replace("عَمْرٍو", "عُثْمَان")) is None
    assert builder.match_offsets(tagged, source.replace("هَذَا ", "هَذَا")) is None
    assert builder.match_offsets(tagged.replace("</NAR>", ""), source) is None
    assert builder.match_offsets("حدثنا زيد عن عمرو هذا الخبر", source) is None


def test_lookup_fails_closed_on_wrong_id_and_edited_audio_text(monkeypatch):
    text = "Arabic source text"
    sha = hashlib.sha256(text.encode()).hexdigest()
    monkeypatch.setattr(source_isnad, "_index", lambda: {
        "url": "https://doi.org/10.17632/5xth87zwb5.5",
        "source": "Attributed source",
        "records": {"bukhari:42": [sha, 0, 6, 38]},
    })
    assert source_isnad.edition_isnad("bukhari:42", text)["isnad_ar"] == "Arabic"
    assert "38" in source_isnad.edition_isnad("bukhari:42", text)["isnad_reference_label"]
    assert source_isnad.edition_isnad("bukhari:42", text + " ") == {}
    assert source_isnad.edition_isnad("muslim:42", text) == {}


def test_index_contains_source_spans_for_all_seven_collections():
    doc = source_isnad._index()
    assert set(doc["counts"]) == {"bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "malik"}
    assert len(doc["records"]) == sum(doc["counts"].values()) == 13436
