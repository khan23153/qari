# Islamic Library content and provenance

## Source-only Arabic sanad
The index contains only spans explicitly annotated as SANAD in Sanadset
650K v5, Mghari, Bouras and El Hibaoui, CC BY 4.0:
https://doi.org/10.17632/5xth87zwb5.5 (data paper: 10.1016/j.dib.2022.108540).
The public conversion is from https://huggingface.co/datasets/freococo/650k_sanadset,
whose original CSV's SHA-256 matches the publisher's v5 object
`bbe4fd3d9ef797a78c9ddfdc7d31a9d2185c2f7efa0ecee75c9fc46b6dcfb5b3`.
Converted parquet SHA-256s: `4c9388be5e93d1f0a100fcd7e52d9621099ca13ad0fdbf2aadb87c26591cca22`,
`d81c47afa2ef072c3191ca7da477688e7b4cf0087750ba3ecf81e57a1f410ca4`,
`00137874c00976cef9b719ecaad5fd960ba51b443d60b9a1bfae8c95c1d6afba`.

The index matches a unique full Arabic text within the corresponding
collection, preserving word boundaries and every base letter. Text or number
alone across collections is never a match. The exact SHA-256 of the app's
Arabic record is rechecked at request time. The service displays a verbatim
slice of that record at the source-tagged boundaries. It does not reconstruct
a chain, infer a narrator, apply a new grade, or claim personal scholarly
verification of the corpus. Existing curated chains are untouched; absent
or ambiguous records show unsegmented original text and a clear status.
This replaces the previous unreleased, small editorial-excerpt experiment.

## Weak & Fabricated Index
The index is a browseable, paginated set of assessments already attributed to
named scholars in the app's Arabic source editions (fawazahmed0/hadith-api).
All listed assessments remain attached, including disagreements. The index
does not classify a narration itself or imply comprehensive coverage. It
includes only explicit weak/fabrication labels in its five source editions
and the existing curated records. Excerpts are short previews of source
Arabic, not new translations. The offline view is just the bundled sample.

## Catalog
Historical Tafsir, Ilm al-Rijal, fiqh and hadith-criticism entries, and official
fatwa or collective-resolution archives, link to the cited edition/authority.
Modern full texts and translations are not republished. A work devoted to
fabricated narrations records its author's analysis, not a universal ruling.
Fatwa links preserve the institution, country, and nature of the material.

## Offline chapter behavior
An offline chapter with no bundled hadiths shows an explanatory message and a
Retry control. Retry overrides the automatic offline cooldown on user tap,
without forcing every other screen to probe the server repeatedly.
