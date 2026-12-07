# GPIT — Initial Human Readability Review Notes

**Review date:** 2026-12-08  
**Review type:** Preliminary document/readability feedback supplied by the project user  
**Scope:** The GPIT dataset-license review request and the public-evidence review for the six candidate source groups  
**Training status:** **HOLD — all six source groups remain unapproved**

## 1. Purpose and limitations

This note records feedback relayed by the project user after an adult/companion read the review materials. It is a record of the feedback received, not an independent legal opinion, legal clearance, or confirmation that the reviewer has professional legal qualifications. The reviewer's identity and qualifications have not been independently verified.

The feedback concerns whether the materials are understandable and which issues deserve further examination. It does not grant permission to use any dataset and does not change GPIT's approval controls.

## 2. Summary of feedback received

The reviewer reported that the request and audit materials were organized, structured, and understandable. The purpose was understood as checking the legal status of data sources before using them in model development.

The reviewer highlighted these areas for additional examination:

1. **Wikipedia-derived sources (indonesian-nlp/wikipedia-id and sabilmakbar/indo_wiki):** confirm the applicable license(s), attribution obligations, share-alike requirements, and how those conditions apply to the exact snapshots and intended downstream use.
2. **Azzindani / Indonesian Regulation QA:** clarify whether the repository's Apache-2.0 declaration covers the regulation text, extracted source material, generated question-answer pairs, or only the project's own code/arrangement. Trace the underlying public portals and documents.
3. **Synthetic and translated data:** verify the authority behind any CC0 dedication, generator-model and prompt/source-material terms, and the rights chain for translated or derivative corpora.

The reviewer recommended obtaining further review from someone competent in copyright law and dataset licensing. The reviewer considered the current HOLD status a prudent precaution while evidence remains incomplete.

## 3. Project interpretation and follow-up

The feedback is treated as a useful issue-spotting and readability review. It does not resolve the legal questions. The project should:

- Keep all six candidate source groups on HOLD.
- Preserve the existing separation between training and validation/decontamination data.
- Resolve exact upstream revisions, source files, provenance, and file hashes before any intake.
- Obtain authoritative license and provenance evidence for the exact subsets proposed for use.
- Have a suitably qualified adult legal reviewer assess the rights chain and intended activities, including preprocessing, pretraining, conversational fine-tuning, checkpoint storage, and any planned distribution.
- Record any eventual decision per exact source subset, with scope, conditions, reviewer role, date, and evidence reference.

No external maintainer contact is recorded as having been sent. No dataset has been downloaded or moved into a training directory as a result of this review note. No approval flag or training manifest has been changed.

## 4. Current disposition

| Source group | Status | Main follow-up |
|---|---|---|
| Azzindani / Indonesian Regulation QA | HOLD | Clarify scope of Apache-2.0 and trace underlying regulation sources and generated QA |
| Mendeley SNLI Indo | HOLD | Reconcile the translated release's CC BY 4.0 statement with upstream SNLI and any incorporated third-party material |
| IndoNLP Cendol Collection v2 | HOLD | Map retained records/subsets to their original datasets and licenses |
| indonesian-nlp / wikipedia-id | HOLD | Verify snapshot, applicable Wikimedia terms, and attribution provenance |
| project_synthetic_generator | HOLD | Verify rights holder, CC0 authority, generator terms, and source/prompt provenance |
| sabilmakbar / indo_wiki | HOLD | Verify snapshot, CC BY-SA/GFDL obligations, and intended distribution implications |

**Result:** The initial human readability review is recorded. It is not a legal approval. **0 of 6 source groups are approved for GPIT training.**

## 5. Related records

- docs/dataset-public-evidence-review-2026-12-07.md
- docs/dataset-clarification-and-evidence-packet.md
- docs/dataset-rights-review-gate.md
- docs/sansaks-dataset-source-audit.md
