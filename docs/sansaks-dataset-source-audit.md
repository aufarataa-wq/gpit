# Source-level audit: sansaks/dataset_indonesia

Research date: 2026-12-07  
Target project: GPIT  
Dataset under review: https://huggingface.co/datasets/sansaks/dataset_indonesia  
Exact reviewed snapshot: Hugging Face `main` as visible on 2026-12-07. The public file browser showed a repository commit `d15419a` for the latest listed file-tree snapshot; the source manifest page separately showed commit `cdd9332`. These are not asserted to be one immutable dataset revision. Before any legal review or download, resolve and record one exact commit SHA for the complete repository snapshot.

## Executive finding

**Decision: HOLD. Do not add this mixed corpus to GPIT training.**

The corpus has useful source metadata and substantial volume, but its repository license is explicitly `other`, and the repository's own LICENSE says no single license applies to all records. The source manifest identifies six source groups, but several entries only summarize license claims and do not provide enough evidence to conclude that the complete downstream training use is cleared.

This is a technical/provenance assessment, not a legal opinion. Only a qualified adult reviewer can decide whether any exact subset is legally acceptable for GPIT's planned training and model distribution.

## Published corpus structure

The dataset card reports:
- 523,045 training records and 98,740,642 SentencePiece tokens.
- 13,135 validation/decontamination records and 1,260,747 tokens.
- Total reported size: 100,001,389 tokens, not words.
- Training categories: encyclopedic/factual, instruction-QA, reasoning/math, code explanations, multi-turn dialogue, and negative-contrast examples.
- The card says validation/decontamination records must not be mixed into training.

The repository contains 15 training JSONL shards and a validation file. The Hugging Face viewer currently fails because one provenance object includes an optional `generator_model` field not declared in the viewer's nested schema. This is a schema mismatch in the viewer path, not proof that the JSONL data itself is corrupt. It does mean GPIT must independently validate the raw JSONL and schema before considering any import.

## Source-by-source findings

The following counts are copied from the dataset's published `sources_manifest.json`; they are publisher-reported counts, not independently recomputed counts.

| Source in manifest | Train records | Train tokens | Declared evidence in manifest | Preliminary GPIT assessment |
|---|---:|---:|---|---|
| Azzindani/Indonesian_Regulation_QA | 60,616 | 13,273,774 | Apache-2.0 declared by source; underlying regulation-source terms remain subject to review | Hold. Narrow legal article QA, generated from public regulation sources. Need inspect upstream portals, underlying documents, generation method, and permission scope. |
| Mendeley SNLI Indo | 73,085 | 3,591,925 | CC BY 4.0 recorded in original provenance | Hold. Mendeley says this dataset is translated from Stanford SNLI. Stanford states SNLI is CC BY-SA 4.0 and includes Flickr30k-derived content. The downstream CC BY 4.0 declaration must be reconciled with upstream share-alike and attribution obligations. |
| IndoNLP Cendol Collection v2 | 27,442 | 7,231,863 | Apache-2.0 stated by source card; derived multi-turn wrapper | Hold. Dataset card describes a large instruction/chat collection, but source manifest does not enumerate which original component datasets contribute to these selected records or their record-level licenses. Need inspect paper, subset composition, upstream terms, and wrapper transformation. |
| indonesian-nlp/wikipedia-id | 239,972 | 18,208,669 | Source metadata requires Wikipedia license verification | Hold. Wikipedia-derived text needs applicable Wikimedia attribution/share-alike compliance and exact source revision evidence. |
| project_synthetic_generator | 40,955 | 3,450,188 | CC0-1.0 project-generated; category-specific validation and deduplication claimed | Hold pending provenance. Confirm who created/commissioned the examples, generator model and terms, source prompts/materials, and whether all records are actually synthetic. The schema mismatch involving optional `generator_model` should be resolved and audited. |
| sabilmakbar/indo_wiki | 80,975 | 52,984,223 | CC BY-SA 3.0 and GFDL declared by source card | Hold. Large Wikipedia-derived subset. Review both license obligations, attribution/share-alike, upstream terms, and exact revision/provenance before use. |

The manifest totals 523,045 train records and 98,740,642 tokens across these six groups, matching the dataset card's training totals.

### 1. Azzindani Indonesian Regulation QA

Source links:
- https://huggingface.co/datasets/Azzindani/Indonesian_Regulation_QA
- https://huggingface.co/datasets/Azzindani/ID_REG_Parsed
- https://huggingface.co/datasets/Azzindani/ID_REG

The source card describes automatically generated question-answer pairs mapped to parsed Indonesian regulation articles. It says the parsed articles came from public regulation databases and portals. The related ID_REG_Parsed card describes article-level extraction from PDFs. The dataset repository declares Apache-2.0, but this declaration alone does not establish that every underlying government document, portal copy, scan, annotation, and generated derivative is covered by that license.

Visible examples repeat many near-identical question templates asking for the wording of a particular legal article. This is useful for a narrow legal-QA task, but it is not evidence of broad, natural human conversation. For GPIT, it should not dominate general conversational SFT.

Required follow-up:
- Identify the exact government portal and document for each retained source family.
- Record portal terms and the underlying document's legal status and reuse conditions.
- Confirm whether generated question templates and answer mappings are covered by the publisher's license.
- Check duplicates and template repetition before any SFT consideration.
- Keep the source excluded until a qualified adult reviewer records a decision.

### 2. SNLI Indo from Mendeley Data

Source links:
- https://data.mendeley.com/datasets/k4tjhzs2gd/1
- https://nlp.stanford.edu/projects/snli/
- https://huggingface.co/datasets/stanfordnlp/snli

Mendeley describes SNLI Indo as a direct Indonesian translation of the Stanford Natural Language Inference corpus using Google Cloud Translation API. Mendeley displays CC BY 4.0 for its version. Stanford's SNLI page states that the original SNLI corpus is CC BY-SA 4.0 and notes that it includes content from Flickr30k, also under an Attribution-ShareAlike license.

This is a material license-chain question. A downstream CC BY 4.0 label must not be assumed to remove or supersede obligations attached to the translated upstream corpus. The adult reviewer must determine the applicable terms for the original SNLI content, Flickr30k-derived material, translation, redistribution, and model-training use.

Task suitability is also limited: natural-language inference pairs can help reasoning/classification but are not ordinary multi-turn conversation.

Required follow-up:
- Obtain the complete Mendeley dataset license and its rights-holder statement.
- Review the Stanford SNLI license and Flickr30k attribution/share-alike requirements.
- Confirm the translation/derivative-work permissions and required notices.
- Keep it unapproved until the license chain is resolved.

### 3. IndoNLP Cendol Collection v2

Source links:
- https://huggingface.co/datasets/indonlp/cendol_collection_v2
- https://github.com/IndoNLP/cendol
- https://arxiv.org/abs/2404.06138

The Hugging Face card declares Apache-2.0 and describes a large collection of Indonesian and regional-language instruction/chat prompts. The source manifest says GPIT's selected records are a derived multi-turn wrapper. The source manifest does not identify which original subset/dataset keys are included in those 27,442 records or provide record-level provenance to each original source.

A license on the collection repository is useful evidence but does not, by itself, settle the rights of all upstream task datasets that may have been assembled into the collection. The card's broad description is not a substitute for inspecting the paper, dataset composition, and original licenses.

Required follow-up:
- Map every retained record to its original Cendol dataset/subset and dataset key.
- Read the Cendol paper and source dataset documentation.
- Identify upstream licenses and any non-commercial, attribution, share-alike, or research-only restrictions.
- Verify that the transformation into multi-turn format is covered.
- Keep untraceable rows out of GPIT.

### 4. Indonesian Wikipedia sources

Source links:
- https://huggingface.co/datasets/indonesian-nlp/wikipedia-id
- https://huggingface.co/datasets/sabilmakbar/indo_wiki

The GPIT manifest itself says the original `wikipedia-id` metadata requires license verification. The `sabilmakbar/indo_wiki` card declares CC BY-SA 3.0 and GFDL, and identifies Wikipedia as its source dataset. The mixed corpus card also acknowledges applicable CC BY-SA/GFDL obligations.

Required follow-up:
- Record exact upstream snapshot/revision, article URL, and source revision where available.
- Obtain the full applicable license texts and identify which license applies to which records.
- Define attribution and share-alike compliance for preprocessing and intended checkpoint/model distribution with the qualified reviewer.
- Exclude rows whose source or license cannot be established.

### 5. Project-generated synthetic records

The source manifest attributes 40,955 training records to `project_synthetic_generator` and states CC0-1.0. The dataset card says generated examples were filtered and deduplicated. This is not enough to independently establish provenance.

Required follow-up:
- Inspect every available provenance field, including optional `generator_model`.
- Identify the person or organization that generated and released the records.
- Verify the generator model's terms and whether prompts or source texts contain third-party material.
- Confirm the claimed CC0 dedication is validly made by the relevant rights holder.
- Keep records with missing or contradictory provenance out of training.

## Technical and content-quality risks

1. The Dataset Viewer currently fails on a nested provenance schema mismatch involving `generator_model`. Inspect raw JSONL, validate every shard against the schema, and preserve unknown provenance fields rather than silently dropping them.
2. The card says the dataset has not been human fact-checked sentence by sentence. Programmatic cleaning and arithmetic checks do not verify every factual claim.
3. Some sources are synthetic or template-driven. Measure near-duplicates and template concentration so record count does not overstate conversational diversity.
4. The source groups serve different purposes. Wikipedia prose is pretraining material; NLI is inference data; regulation QA is narrow legal instruction data; Cendol is instruction/chat data; generated examples need provenance review. Do not merge them into one undifferentiated SFT dataset.
5. The publisher's 100M-token count is not a one-million-word count. GPIT must recount actual words after rights filtering, quality filtering, deduplication, and language selection.
6. Validation/decontamination records must remain out of training.

## Required decision for GPIT

Current state for all six source groups: **not approved**.

Do not:
- copy the full corpus into GPIT's training directory;
- set `approved: true` in GPIT's manifest;
- start pretraining or fine-tuning on these records;
- assume Apache-2.0, CC BY 4.0, CC BY-SA, GFDL, or CC0 on one repository automatically clears all upstream material.

Next safe step:
1. Resolve and pin the exact source repository revision.
2. Obtain the exact files and compute file hashes in a controlled review workspace.
3. Split the corpus into six source-specific intake groups and retain all provenance fields.
4. Prepare a rights evidence packet for a qualified adult reviewer.
5. Only after a documented decision, create separate GPIT manifest entries for the exact approved subsets and permitted purposes.

## Evidence reviewed

- Dataset card and corpus composition: https://huggingface.co/datasets/sansaks/dataset_indonesia
- Source manifest: https://huggingface.co/datasets/sansaks/dataset_indonesia/blob/main/sources_manifest.json
- Repository LICENSE notice: https://huggingface.co/datasets/sansaks/dataset_indonesia/blob/main/LICENSE
- Azzindani source card: https://huggingface.co/datasets/Azzindani/Indonesian_Regulation_QA
- Azzindani parsed regulation source: https://huggingface.co/datasets/Azzindani/ID_REG_Parsed
- Mendeley SNLI Indo description and license: https://data.mendeley.com/datasets/k4tjhzs2gd/1
- Stanford SNLI license and Flickr30k note: https://nlp.stanford.edu/projects/snli/
- Cendol Collection v2 card: https://huggingface.co/datasets/indonlp/cendol_collection_v2
- sabilmakbar Indonesian Wikipedia archive: https://huggingface.co/datasets/sabilmakbar/indo_wiki
