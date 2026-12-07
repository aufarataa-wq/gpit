# Dataset clarification and evidence packet

Status: preparation template only  
Applies to: `sansaks/dataset_indonesia` and its six declared source groups  
Training status: **HOLD — no source in this packet is approved**

This document prepares questions and an evidence trail for source maintainers and a qualified adult reviewer. It does not establish legal permission, provide legal advice, or constitute approval. No maintainer has been contacted merely because this document exists.

## 1. Non-negotiable handling rules

- Keep every candidate source out of pretraining and conversational SFT until an authorized review decision is recorded.
- Do not change `approved: false` or bypass GPIT's data approval gate.
- Keep training and validation/decontamination splits separate.
- Pin an immutable upstream revision before downloading. Record the full commit/revision, retrieval date, exact file paths, and SHA-256 hashes.
- Preserve original license files, dataset cards, source manifests, notices, and provenance fields.
- Do not publish private correspondence, personal data, credentials, or confidential legal documents in this repository. Store private evidence in an access-controlled location and put only a non-sensitive reference here.
- A maintainer's reply is evidence, not an automatic legal approval. A qualified adult reviewer must assess its scope and any conditions.

## 2. Questions for each source maintainer

Ask only questions that the public documentation does not already answer. Request links to authoritative documentation or written confirmation from someone authorized to speak for the relevant rights holder.

### A. Azzindani/Indonesian_Regulation_QA

1. Which exact upstream regulation portals and documents were used for each retained subset?
2. Are the parsed documents, extracted article text, question templates, and generated answers all covered by the repository's Apache-2.0 declaration, or do separate terms apply?
3. What exact source revision, download date, and file list correspond to the published release?
4. Are there attribution, portal terms, database rights, or other restrictions that downstream users must preserve?
5. Does the license statement cover model training and the intended distribution of trained checkpoints, or only the dataset files?

### B. Mendeley SNLI Indo

1. Who owns or controls the rights in the Indonesian translation, and what rights were granted for its release?
2. How does the displayed CC BY 4.0 license apply to the Stanford SNLI source, whose published terms identify CC BY-SA 4.0 and note Flickr30k-derived material?
3. Which attribution, share-alike, and notice obligations apply to the translated records and downstream derivatives?
4. Is there a rights-holder statement that expressly addresses translation, machine-learning training, and the intended checkpoint distribution?
5. Which exact version and files were incorporated into the mixed corpus?

### C. IndoNLP Cendol Collection v2

1. Which exact component datasets, subsets, and record IDs are represented in the 27,442 selected records?
2. Can the maintainer provide a mapping from each retained row to its original dataset and license?
3. Do any component datasets carry non-commercial, research-only, attribution, share-alike, or other restrictions?
4. Is the multi-turn transformation documented, and are its rights covered by the declared license?
5. Which immutable release and files correspond to the records used?

### D. indonesian-nlp/wikipedia-id

1. Which Wikimedia dump or upstream revision was used, and what exact snapshot date applies?
2. Are article titles, URLs, revision IDs, and required attribution data retained or recoverable?
3. Which license version and notices apply to the exact files?
4. What compliance approach does the maintainer document for redistribution and derivative datasets?
5. Which exact commit and file hashes correspond to the mixed-corpus import?

### E. project_synthetic_generator

1. Who created the examples and who had authority to dedicate the relevant rights under CC0-1.0?
2. Can the maintainer provide the generator source/code version, generation date, and complete provenance fields, including `generator_model` where present?
3. Which model and model terms were used, and were prompts or source materials based on third-party copyrighted or personal content?
4. Were any examples copied, transformed, or generated from source datasets that carry separate conditions?
5. Does the CC0 statement cover every retained record, rather than only the generator software or repository?

### F. sabilmakbar/indo_wiki

1. Which exact upstream Wikipedia dump/revision and file snapshot were used?
2. Which license applies to each component, and how are the declared CC BY-SA 3.0 and GFDL notices/attributions represented?
3. Are article URLs, revision IDs, authorship/attribution data, and required notices available?
4. What downstream share-alike and redistribution conditions does the maintainer identify?
5. Which exact release, files, and hashes were imported into the mixed corpus?

## 3. Copy-ready maintainer message

Subject: Clarification of dataset provenance and license scope for research review

Hello,

I am reviewing the provenance and reuse conditions of the dataset [DATASET NAME] for a small language-model research project.

Before considering any use, I would like to verify the rights and provenance for the exact version and subset listed below:

- Dataset/release:
- Immutable revision or commit:
- Exact files/subsets:
- Intended activities under review: downloading, preprocessing, filtering, tokenization, model training, evaluation, checkpoint storage, and possible checkpoint distribution.

Could you please point me to the authoritative license and provenance documentation for these exact materials? In particular, I would appreciate clarification of any upstream datasets, third-party content, attribution or share-alike requirements, non-commercial/research-only restrictions, consent/privacy conditions, and whether the stated permissions cover model training and the intended checkpoint use.

I understand that a repository-level license may not cover every upstream record. If any part is not covered or cannot be verified, please identify the affected subset so it can remain excluded.

Thank you for your time.

Regards,  
[Sender]

Do not send this message until an appropriate adult has reviewed the recipient, scope, and wording. Do not claim to represent a rights holder or organization unless that is accurate.

## 4. Evidence log template

Create one record per exact source subset. Do not combine sources merely because they appear in one mixed corpus.

| Field | Value to record |
|---|---|
| Source group | Exact upstream dataset name |
| Maintainer / rights holder | Verified public identity or organization |
| Contact channel | Public project channel; keep private details private |
| Dataset URL | Canonical source URL |
| Immutable revision | Full commit, tag, dump ID, or version |
| Retrieval date | UTC date |
| Files | Exact relative paths |
| SHA-256 | Hash for every retrieved file |
| License | Exact identifier and version |
| License evidence | URL and archived copy/reference |
| Upstream dependencies | Dataset/component and its license |
| Training scope | Explicit evidence for pretraining or conversational SFT |
| Checkpoint scope | Evidence for storage and intended distribution |
| Attribution / notices | Exact obligations identified |
| Share-alike / other limits | Exact conditions identified |
| Privacy / consent | Evidence and restrictions; no personal data in this public log |
| Maintainer response | Date and non-sensitive evidence reference |
| Reviewer | Qualified adult reviewer and role |
| Decision | HOLD / APPROVED WITH CONDITIONS / REJECTED |
| Approved subset | Exact files/records and permitted purpose |
| Review date | Date of documented decision |

## 5. Decision criteria

A source may move out of HOLD only when all applicable items are evidenced for the exact subset and intended use:

- Immutable source snapshot and file hashes are recorded.
- The license and rights chain for underlying material are understood.
- The permission scope covers the proposed processing and training activity.
- Attribution, share-alike, notice, and distribution requirements are documented.
- Privacy, consent, and personal-data issues have been reviewed.
- Data quality and provenance checks have passed.
- A qualified adult reviewer has recorded the decision, scope, restrictions, date, and evidence reference.

Possible outcomes:

- **HOLD:** evidence is missing, conflicting, or not yet reviewed.
- **APPROVED WITH CONDITIONS:** only the exact subset and purpose stated by the reviewer may be used, subject to listed conditions.
- **REJECTED:** the subset is excluded from GPIT.

No automatic approval is allowed based on a maintainer reply, a repository badge, an automated audit, or a successful test run.

## 6. Current source register

| Source group | Current state | Main unresolved item |
|---|---|---|
| Azzindani/Indonesian_Regulation_QA | HOLD | Underlying document/portal terms and derived QA scope |
| Mendeley SNLI Indo | HOLD | CC BY 4.0 vs upstream SNLI/Flickr30k obligations |
| IndoNLP Cendol Collection v2 | HOLD | Record-level upstream dataset and license mapping |
| indonesian-nlp/wikipedia-id | HOLD | Exact snapshot, license, and attribution provenance |
| project_synthetic_generator | HOLD | Rights holder, generator terms, and CC0 provenance |
| sabilmakbar/indo_wiki | HOLD | Exact snapshot and CC BY-SA/GFDL compliance |

## 7. Relationship to existing GPIT controls

This packet supplements, and does not replace:

- `docs/sansaks-dataset-source-audit.md`
- `docs/dataset-rights-review-gate.md`
- `docs/dataset-candidate-register.md`
- `docs/dataset-source-separation-plan.md`
- `docs/dataset-partitioner.md`

The JSONL partitioner is a review-workspace tool. Its successful tests do not mean the actual mixed corpus has been downloaded, partitioned, legally cleared, or approved for training.
