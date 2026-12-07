# GPIT — Public Evidence Collection for Dataset Rights Review

**Review date:** 2026-12-07  
**Scope:** Publicly accessible source cards and repository metadata for the six upstream source groups declared by `sansaks/dataset_indonesia`.  
**Status:** Preliminary evidence collection only. This document is not legal advice, a rights clearance, or approval to train. All six source groups remain **HOLD** until the evidence gaps below are resolved and a competent adult reviewer completes the rights review.

## Executive result

The composite dataset explicitly describes itself as mixed-source, marks its repository-level license as `other`, and says users must follow each upstream source's license and attribution requirements. It specifically flags Wikipedia-derived subsets and legal QA / derived dialogue data for further review. Its Dataset Viewer currently reports a schema-cast failure because records contain an optional `provenance.generator_model` field that is absent from the inferred schema. That viewer error is a schema compatibility problem; it does not establish that the underlying JSONL is corrupt.

Public metadata is useful evidence, but it does not prove that every retained record is covered by the displayed license. In particular, a dataset card's Apache/CC label cannot automatically license third-party material incorporated into the dataset.

## Source-by-source evidence

### 1. Azzindani / Indonesian Regulation QA

**Public evidence**
- Hugging Face dataset card: https://huggingface.co/datasets/Azzindani/Indonesian_Regulation_QA
- Dataset README: https://huggingface.co/datasets/Azzindani/Indonesian_Regulation_QA/blob/main/README.md
- The card displays Apache-2.0 metadata.
- The README says the QA pairs are automatically generated and grounded in parsed articles collected from public Indonesian regulation databases and portals. It does not provide a complete record-level source URL and rights chain in the material reviewed here.

**Remaining checks**
- Identify the exact upstream regulation portal and source URL for each retained record.
- Confirm whether the Apache-2.0 label is intended to cover only the dataset's own selection/arrangement/code or also the generated QA text.
- Check the terms and provenance of any third-party portal documents, scans, annotations, or parsed text.
- Preserve article/source identifiers and attribution where required.

**Preliminary disposition:** HOLD. Public-law text may have a different copyright status from portal presentation, scans, editorial material, and generated annotations. Do not infer blanket clearance from the repository label.

### 2. SNLI Indo / Mendeley

**Public evidence**
- Mendeley record: https://data.mendeley.com/datasets/k4tjhzs2gd/1
- Mendeley identifies SNLI Indo as a translation of the Stanford Natural Language Inference corpus using Google Cloud Translation, with 569,030 retained sentence pairs.
- The Mendeley record displays CC BY 4.0.
- The record links the Stanford SNLI project as the source dataset: https://nlp.stanford.edu/projects/snli/
- The composite dataset card identifies a CC-BY-4.0 NLI source.

**Remaining checks**
- Obtain and inspect the exact Stanford SNLI license/terms applicable to the snapshot used.
- Establish whether the Mendeley CC BY 4.0 grant covers the translated derivative corpus and whether the original SNLI conditions impose additional obligations.
- Check whether any image-derived captions or other third-party material are present in the exact retained subset; do not assume they are absent merely because this is a text translation.
- Record required attribution and any share-alike or other upstream conditions after confirming the applicable source terms.

**Preliminary disposition:** HOLD. The Mendeley metadata is positive evidence for the translated release, but the upstream rights chain still needs reconciliation.

### 3. IndoNLP Cendol Collection v2

**Public evidence**
- Hugging Face dataset card: https://huggingface.co/datasets/indonlp/cendol_collection_v2
- IndoNLP project repository: https://github.com/IndoNLP/cendol
- The Hugging Face card displays Apache-2.0 and describes the NusaT2T v2 general and human-centric prompt collection.
- The card describes Cendol model licensing, but the public description reviewed does not provide a complete record-level map of the original datasets or materials used to assemble every prompt/response subset.

**Remaining checks**
- Map every retained `dataset_name` / `subset_name` / `dataset_key` combination to its originating dataset and license.
- Determine whether the Apache-2.0 statement is expressly applicable to the dataset records themselves, and whether it can cover any incorporated third-party content.
- Check source-specific attribution, redistribution, and derivative-work terms before importing any subset.

**Preliminary disposition:** HOLD. The collection-level license statement is not a substitute for upstream provenance of mixed-source records.

### 4. indonesian-nlp / wikipedia-id

**Public evidence**
- Hugging Face dataset: https://huggingface.co/datasets/indonesian-nlp/wikipedia-id
- Current card shows Indonesian text with train and test splits. The README metadata reports approximately 1.30 million train records and 144,632 test records.
- The README is minimal and does not state a license in the reviewed metadata.
- The composite dataset's source manifest marks this source's license as requiring verification.

**Remaining checks**
- Confirm the exact Wikipedia dump/snapshot date and revision provenance.
- Confirm the applicable Wikimedia content license for that snapshot and the obligations for attribution and share-alike.
- Verify whether the dataset includes only Wikipedia article text or also material with separate rights.
- Keep test/decontamination material separate from training.

**Preliminary disposition:** HOLD. The current dataset card/README does not provide sufficient license evidence by itself.

### 5. project_synthetic_generator

**Public evidence**
- The composite dataset card describes a project-generated synthetic subset and says generated examples are marked in provenance.
- Composite dataset card: https://huggingface.co/datasets/sansaks/dataset_indonesia
- The card says the repository is mixed-source and that users must follow upstream source terms. Public material reviewed does not establish a complete rights-holder statement, generator-model terms, prompt provenance, or a verifiable CC0 dedication for every retained synthetic record.

**Remaining checks**
- Identify the person/entity that created the records and is authorized to dedicate any rights to CC0.
- Obtain the exact CC0 declaration and evidence that the declarant controls the relevant rights.
- Identify the generator model/version and review its applicable terms.
- Check prompts, templates, source passages, and human edits for third-party or personal data.
- Verify that synthetic records are correctly tagged and can be isolated from non-synthetic material.

**Preliminary disposition:** HOLD. A `synthetic=true` marker or a claimed CC0 label is not, by itself, proof of rights ownership or a valid dedication.

### 6. sabilmakbar / indo_wiki

**Public evidence**
- Hugging Face dataset: https://huggingface.co/datasets/sabilmakbar/indo_wiki
- README: https://huggingface.co/datasets/sabilmakbar/indo_wiki/blob/main/README.md
- The repository displays both CC BY-SA 3.0 and GFDL metadata.
- The README describes the data as extracted from Wikipedia HF and processed with repository scripts. It includes multiple Indonesian and regional-language Wikipedia-derived subsets.
- The composite dataset card explicitly flags Wikipedia-derived subsets as subject to applicable CC BY-SA/GFDL terms.

**Remaining checks**
- Identify the exact upstream Wikipedia dump/revisions and the license applicable to each language/source snapshot.
- Determine which license applies to each retained file/record and whether both licenses are offered for the relevant material.
- Document attribution and share-alike compliance for dataset redistribution and any downstream distribution plan.
- Obtain competent legal review of the implications for distributing a trained checkpoint; do not assume the answer from the dataset card alone.

**Preliminary disposition:** HOLD. The dual-license metadata and Wikipedia-derived provenance require careful attribution and share-alike analysis.

## Cross-source controls

1. Keep all six sources in HOLD. No source is approved by this evidence memo.
2. Do not move any HOLD data into pretraining or SFT directories.
3. Resolve immutable upstream revisions (full commit SHA or versioned snapshot), retrieval date, and file hashes before processing.
4. Retain source identity and license/provenance fields per record. Do not flatten mixed-source rights into a single repository-level license.
5. Keep validation, test, and decontamination splits out of training.
6. Use the GPIT review-only JSONL partitioner to isolate source/split groups in a review or quarantine workspace only. The tool's dry-run mode is the default; writing review outputs does not approve data.
7. Record any maintainer response as evidence with date, exact question, response URL, and the respondent's authority where known. Silence is not permission.
8. Any final legal interpretation or approval must be reviewed by a competent adult legal reviewer. This document makes no legal determination.

## Public sources consulted

- Composite source card: https://huggingface.co/datasets/sansaks/dataset_indonesia
- SNLI Indo / Mendeley: https://data.mendeley.com/datasets/k4tjhzs2gd/1
- Azzindani Indonesian Regulation QA: https://huggingface.co/datasets/Azzindani/Indonesian_Regulation_QA
- IndoNLP Cendol v2: https://huggingface.co/datasets/indonlp/cendol_collection_v2
- indonesian-nlp Wikipedia ID: https://huggingface.co/datasets/indonesian-nlp/wikipedia-id
- sabilmakbar indo_wiki: https://huggingface.co/datasets/sabilmakbar/indo_wiki
- IndoNLP Cendol project: https://github.com/IndoNLP/cendol
