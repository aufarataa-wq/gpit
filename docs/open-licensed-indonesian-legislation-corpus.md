# Indonesian legislation norm corpus: CC BY 4.0 candidate

## Decision

**No separate permission request appears necessary under the published CC BY 4.0 license**, provided GPIT complies with attribution, license notice, change indication, and other applicable CC BY 4.0 conditions. This is a license-based reuse route, not a claim that every legal or privacy issue has been resolved.

Current status: **QUARANTINE / pending qualified-adult review**. It is not yet an approved training source.

## Source

- Dataset: https://huggingface.co/datasets/Fayizz/indonesian-legislation-norms
- Upstream corpus: Qausar, Prabowo, Arifin & Isa, *Indonesian legislation as data: 90,588 norm units*, Mendeley Data DOI https://doi.org/10.17632/8wpjvhh7g2.1
- Dataset card license: CC BY 4.0.
- Corpus coverage: 378 Indonesian regulations, 1945–2024.
- Processed dataset: 74,218 chunks, including 66,292 rows with content role `norma`; the sample importer keeps non-fragment `norma` rows only.
- The dataset card states that source PDFs are official JDIH documents and are not redistributed in this processed dataset.
- Indonesian Copyright Law No. 28/2014 Article 42(b) excludes laws and regulations from copyright protection. Official text: https://jdih.bpkp.go.id/pencarian/MjQxMg%3D%3D/VVUgTm9tb3IgMjggVGFodW4gMjAxNC5wZGY%3D/28/download

## Why this is a stronger candidate

1. It has an explicit CC BY 4.0 license on the processed dataset, unlike corpora whose cards have no license or mix unidentified upstream sources.
2. CC BY 4.0 permits sharing and adaptation, including commercial use, subject to its conditions; a separate individual permission request is not ordinarily needed for uses covered by that license.
3. The corpus is limited to Indonesian legislation, with document identifiers, citations, and provenance fields.
4. The original legal instruments are government regulations, which Article 42(b) of Law 28/2014 lists as works without copyright.

## Conditions GPIT must preserve

- Credit Qausar, Prabowo, Arifin & Isa and the Mendeley DOI.
- Credit Fayizz for the processed dataset.
- Link the CC BY 4.0 license.
- Indicate that GPIT filtered and reformatted the source records.
- Preserve document title, article citation, and source identifiers where possible.
- Do not imply the original authors endorse GPIT.
- Do not treat the corpus's legal-status field as current legal advice. The source corpus ends in 2024 and validity metadata can be pending.

## Imported sample

`data/quarantine/indonesian_legislation_norms_sample.jsonl` contains a limited sample extracted from the first 1.2 MB of `chunks.jsonl`. It is not the full 74,218-row dataset. The sample is stored in quarantine and the manifest keeps `approved: false` pending qualified-adult review.

To import the complete filtered corpus into quarantine:

```bash
python -m gpit.import_open_legal_corpus
```

The script downloads only the dataset's public `chunks.jsonl`, retains non-fragment `norma` rows, and writes provenance and attribution fields. It does not approve data or start training.

## What remains before training

- A qualified adult reviews the source card, CC BY 4.0 conditions, and the exact intended use.
- Verify sample quality and duplicate/privacy signals.
- Keep legal-validity caveats and provenance in any derived training/evaluation artifacts.
- Only then update the manifest approval record. The preflight remains fail-closed until that review is recorded.
