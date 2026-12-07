# GPIT source separation and intake plan

Status date: 2026-12-07  
External corpus: https://huggingface.co/datasets/sansaks/dataset_indonesia  
Decision: HOLD ALL SIX SOURCE GROUPS. This is a source separation and evidence plan, not legal approval.

## 1. Snapshot and evidence limits

The Hugging Face file browser showed the repository's latest tree commit with short ID `d15419a`; the `sources_manifest.json` page showed short ID `cdd9332`. These are abbreviated IDs shown by the site, not full immutable SHA values. They must not be treated as a complete reproducibility pin. Before any data is copied, record the full repository commit SHA, exact file paths, file sizes, and SHA-256 hashes for the manifest, schema, license notice, every JSONL shard, and validation file.

The manifest records access_date `2026-08-25`. Several record-level `source_version` fields say `HF main accessed 2026-08-25`; that is a branch label plus date, not an immutable source revision. The source manifest itself has only source names, counts, and short license/provenance notes. It does not provide a per-source full commit SHA or a complete chain of rights evidence.

The dataset repository marks its license as `other`. Its LICENSE file expressly says no single license applies to all records and requires users to comply with per-source upstream terms. Therefore the repository-level label cannot approve the mixed corpus as a whole.

## 2. Exact published source ledger

Counts below are the publisher's manifest counts. They are not independently recounted from the 15 training shards and validation file.

| Source group | Train records | Train tokens | Validation records | Validation tokens | Publisher's license/provenance note | GPIT intake status |
|---|---:|---:|---:|---:|---|---|
| Azzindani/Indonesian_Regulation_QA | 60,616 | 13,273,774 | 1,056 | 403,101 | Apache-2.0 declared by source; underlying regulation-source terms remain subject to review | HOLD |
| Mendeley SNLI Indo | 73,085 | 3,591,925 | 0 | 0 | CC BY 4.0 recorded in original provenance | HOLD |
| IndoNLP Cendol Collection v2 | 27,442 | 7,231,863 | 0 | 0 | Apache-2.0 stated by source card; derived multi-turn wrapper | HOLD |
| indonesian-nlp/wikipedia-id | 239,972 | 18,208,669 | 7,485 | 563,343 | Source metadata requires Wikipedia license verification | HOLD |
| project_synthetic_generator | 40,955 | 3,450,188 | 4,594 | 294,303 | CC0-1.0 claimed for project-generated records | HOLD |
| sabilmakbar/indo_wiki | 80,975 | 52,984,223 | 0 | 0 | CC-BY-SA-3.0 and GFDL declared by source card | HOLD |
| **Total** | **523,045** | **98,740,642** | **13,135** | **1,260,747** | Mixed source; no single corpus-wide license | **HOLD** |

Validation/decontamination records are not training records. Keep them separate and never add them to pretraining or SFT.

## 3. Source-specific separation instructions

### A. Azzindani/Indonesian_Regulation_QA

- Intended technical bucket: factual/legal-domain pretraining only if appropriate; otherwise a narrow legal-QA evaluation or task-specific SFT candidate. Do not present it as general human conversation.
- Source card describes automatically generated, template-driven legal questions mapped to parsed articles. Its upstream parsed regulation collection says it aggregates PDFs from public government portals.
- Apache-2.0 on the dataset repository is not, by itself, proof that every underlying portal copy, PDF, scan, annotation, or derivative is cleared.
- Required evidence: exact upstream portal URLs; source document identifiers and retrieval dates; terms for each portal; any source-specific reuse restrictions; generator authorship and rights; exact source snapshot.
- Exclude all rows whose underlying source cannot be traced.

### B. Mendeley SNLI Indo

- Intended technical bucket: reasoning/NLI task data, not conversational SFT.
- Mendeley describes it as direct Indonesian translation of Stanford SNLI and displays CC BY 4.0.
- Stanford's SNLI project describes the original corpus and its CC BY-SA 4.0 license; the source project also discusses Flickr30k-derived material.
- This creates a license-chain question. Do not assume the downstream CC BY 4.0 label removes obligations attached to upstream material.
- Required evidence: complete Mendeley license and rights-holder statement; exact Stanford SNLI license; applicable Flickr30k terms and notices; legal assessment of translation/derivative and model/checkpoint distribution.

### C. IndoNLP Cendol Collection v2

- Intended technical bucket: candidate conversational SFT only after record-level composition is known.
- Public card declares Apache-2.0 and identifies NusaT2T v2 general and human-centric prompts. The preview schema exposes `dataset_name`, `subset_name`, `prompt_id`, `template_name`, and `dataset_key`.
- The GPIT source manifest does not list which six dataset_key values or upstream source datasets are represented by its 27,442 selected records.
- Required evidence: extract dataset_key/subset_name distribution from retained GPIT records; map each key to the upstream source and license; identify whether each prompt/response is original, transformed, or derived; preserve row-level IDs and attribution.

### D. indonesian-nlp/wikipedia-id

- Intended technical bucket: pretraining prose, not conversational SFT.
- GPIT sample records explicitly say "Wikipedia source license to verify; dataset metadata unspecified". Record source_version is `HF main accessed 2026-08-25`, not a pinned immutable revision.
- Required evidence: source dataset card/license; upstream Wikimedia dump or snapshot identifier; article/page identifiers and revision IDs; exact license notices; attribution/share-alike compliance plan for preprocessing and planned model/checkpoint distribution.
- Exclude records lacking traceable article/revision provenance or with incompatible source terms.

### E. project_synthetic_generator

- Intended technical bucket: separate synthetic candidate pool; never silently merge with human-authored source material.
- Manifest reports 40,955 training and 4,594 validation records and claims CC0-1.0.
- The claim needs confirmation from the person/entity with authority to dedicate the generated material. The provenance schema allows optional `generator_model`, but a field being allowed does not mean every row has it or that generator terms are cleared.
- Required evidence: generator/model and version for each row where applicable; generator license/terms on generation date; creator/commissioning party; prompt/source material provenance; confirmation no third-party protected text was copied; quality and factual review.
- Rows with missing generator provenance or unclear rights stay excluded.

### F. sabilmakbar/indo_wiki

- Intended technical bucket: pretraining prose only, not conversational SFT.
- Source card declares CC BY-SA 3.0 and GFDL and says the data is extracted from Wikipedia-HF. It reports an Indonesian split of 654,287 records.
- Required evidence: exact source commit and source snapshot; source page/revision identifiers; applicable license version per source; attribution and share-alike compliance for retained/modified material and planned distribution.
- Do not infer that a dataset card declaration alone settles all downstream obligations.

## 4. Technical partitioning rules before any import

1. Download only into a quarantined review workspace, never directly into GPIT's training directory.
2. Pin the full dataset repository SHA and calculate SHA-256 for every downloaded file. Store the exact URL, full SHA, filename, byte size, hash, and retrieval timestamp.
3. Preserve the original JSONL byte-for-byte. Do not normalize, remove fields, or rewrite provenance in the source copy.
4. Validate every JSONL row against the published schema and independently allow/preserve all provenance fields. The Hugging Face viewer currently reports a nested provenance cast error involving `generator_model`; the published JSON Schema itself lists `generator_model` as an optional provenance property. Treat this as a viewer/feature-schema mismatch to investigate, not proof that the raw JSONL is corrupt.
5. Partition by exact `source_name` and source-specific source identifiers, not merely by broad category. Keep all original row IDs and provenance.
6. Split each source partition into pretraining prose, task-specific instruction/NLI, conversational SFT, synthetic, and validation/decontamination buckets only where the row content and provenance justify it. A source name or broad category alone is insufficient.
7. Run duplicate, PII, language, content-quality, factuality, and word-count audits separately for each partition.
8. Count actual words after legal exclusion, quality filtering, deduplication, and language filtering. Do not convert token counts into word counts using a guessed ratio.
9. Keep validation/decontamination completely out of training.
10. Do not change any GPIT manifest entry to `approved: true` until a qualified adult reviewer has recorded a source- and purpose-specific decision and evidence.

## 5. Priority order for further investigation

1. **Synthetic subset:** smallest source chain to inspect, but CC0 authorship, generator terms, and prompt provenance still need proof.
2. **Cendol subset:** most relevant to conversation capability, but extract dataset_key/subset_name distribution and upstream licenses first.
3. **SNLI Indo:** useful for reasoning, but resolve upstream license chain before any use.
4. **Wikipedia subsets:** potentially useful for pretraining volume, but require exact revisions, provenance, attribution, and share-alike compliance.
5. **Regulation QA:** narrow domain and large upstream document collection; keep separate from general conversational data.

Priority is an investigation order, not a statement that any source is approved.

## 6. Current decision

All six source groups remain `HOLD`. No records from this corpus are approved for GPIT. No data has been imported into the training pipeline, and no pretraining or fine-tuning is authorized by this technical review.

A qualified adult reviewer must assess the evidence and record an explicit decision for the exact subset and intended use. If evidence is incomplete, the decision remains HOLD. If a source's terms prohibit the intended use, exclude it.

## 7. Evidence links

- Dataset card and corpus summary: https://huggingface.co/datasets/sansaks/dataset_indonesia
- Source manifest: https://huggingface.co/datasets/sansaks/dataset_indonesia/blob/main/sources_manifest.json
- Repository license notice: https://huggingface.co/datasets/sansaks/dataset_indonesia/blob/main/LICENSE
- Validation report: https://huggingface.co/datasets/sansaks/dataset_indonesia/blob/main/final_validation_report.json
- Schema: https://huggingface.co/datasets/sansaks/dataset_indonesia/blob/main/schema.json
- Azzindani Regulation QA: https://huggingface.co/datasets/Azzindani/Indonesian_Regulation_QA
- Azzindani parsed regulations: https://huggingface.co/datasets/Azzindani/ID_REG_Parsed
- Mendeley SNLI Indo: https://data.mendeley.com/datasets/k4tjhzs2gd/1
- Stanford SNLI: https://nlp.stanford.edu/projects/snli/
- Cendol Collection v2: https://huggingface.co/datasets/indonlp/cendol_collection_v2
- Cendol paper: https://arxiv.org/abs/2404.06138
- Indonesian Wikipedia subset: https://huggingface.co/datasets/indonesian-nlp/wikipedia-id
- sabilmakbar indo_wiki: https://huggingface.co/datasets/sabilmakbar/indo_wiki
