# GPIT dataset candidate register

Research snapshot: 2026-12-07. This is a preliminary source inventory, not legal approval. A dataset card or repository license label is a starting point only. A qualified adult reviewer must inspect the exact files, upstream provenance, license text, attribution requirements, privacy implications, and GPIT's intended use before any source is added to `data/manifest.json` with `approved: true`.

## Candidates worth reviewing

### 1. Indonesian Wikipedia rights-cleared subset

- Source: https://huggingface.co/datasets/apricitea/bahasa-indonesia-corpus
- Declared license: CC BY-SA 4.0.
- Dataset card reports 4,835 Indonesian Wikipedia introductory extracts and an estimated 357,242 tokens. This is a token estimate, not a verified word count.
- Positive provenance signals: records include source URL, source revision ID, retrieval timestamp, and license.
- Limitations: only the first five sentences of articles; not a million-word corpus. The publisher explicitly excludes scraped news and older records without revision-level provenance. Its `rights_reviewed` flag is based on a programmatic rule, not individual human legal review.
- GPIT suitability: promising small candidate for broad-text pretraining after independent review. Preserve per-record attribution and check the CC BY-SA 4.0 share-alike and attribution obligations with a qualified adult.
- Status: **not approved for GPIT**.

### 2. DataHive Indonesian conversations sample

- Source: https://huggingface.co/datasets/datahiveai/indonesian-conversations-sample
- Declared license: CC BY 4.0.
- Dataset card reports 11 conversations, 11 unique speakers, and about 3 hours of audio. It states that participants consented to sharing and AI model training, and that personal-information-flagged conversations are excluded.
- Important limitation: transcripts are not included. The published sample is audio plus metadata, so it cannot directly populate GPIT's text-only conversation JSONL. Do not create transcripts from it unless the rights holder confirms in writing that transcription and reuse of transcripts for this exact text-model training purpose are covered.
- GPIT suitability: possible later speech/transcript research only after rights-holder confirmation; not a ready-made text SFT corpus.
- Status: **not approved for GPIT**.

### 3. IndoToD task-oriented dialogue dataset

- Source: https://github.com/dehanalkautsar/IndoToD
- Repository states the datasets are CC BY-SA 4.0 and describes manually annotated Indonesian/English task-oriented dialogues derived from CamRest and SMD.
- Limitation: dialogues focus on narrow task-oriented domains such as restaurant and in-car assistance. Upstream dataset terms and derivative-work obligations should also be checked, not just the IndoToD repository's license statement.
- GPIT suitability: potentially useful as a small task-oriented evaluation slice, not as the main source for broad natural conversation. Keep it out of general SFT until the upstream rights review is complete.
- Status: **not approved for GPIT**.

### 4. Indonesian Wikipedia archive (large candidate)

- Source: https://huggingface.co/datasets/sabilmakbar/indo_wiki
- Dataset card declares CC BY-SA 3.0 and GFDL. Its Indonesian-only deduplicated split reports 654,287 records and about 1.10 GB of dataset data; this is a storage-size figure, not a word count.
- Records expose article URL, title, and text. The repository describes deduplication and preprocessing, but the card does not establish per-record revision-level provenance in the same way as the smaller rights-cleared subset.
- Important conditions: review both CC BY-SA 3.0 and GFDL obligations, attribution, share-alike implications, upstream Wikimedia terms, exact revision/provenance availability, and whether the intended model-training and distribution setup complies.
- GPIT suitability: promising large Indonesian pretraining candidate if the qualified adult review clears the exact data split and obligations. It is encyclopedic text, not natural conversation, so it cannot replace conversational SFT data.
- Status: **not approved; human and provenance review required**.

### 5. Cleanesia Indonesian text corpus

- Source: https://huggingface.co/datasets/ripkiiiii/cleanesia
- Dataset card declares CC0-1.0 and reports 70,587 documents / 36,468,751 words.
- The card lists mixed source domains: encyclopedia, legal documents, news, and web. Previewed records include local-government legal documents; the card also names Wikipedia, CulturaX (mC4 + OSCAR), JDIH, and press releases.
- Critical limitation: a repository-level CC0 label does not automatically prove that every upstream document can be relicensed or used for model training. The card's mixed-source provenance needs per-source and, where necessary, per-record rights review. News and ordinary web text are not automatically free to reuse.
- GPIT suitability: potentially large enough for the word-count target, but **do not download into the training corpus or use for training** until the source-level rights and privacy review is complete. If rights cannot be established, exclude the affected records.
- Status: **deferred / not approved**.

### 6. Indonesian dialogue scenarios

- Source: https://huggingface.co/datasets/LorthGyu/indonesian-dialogue-scenarios
- Dataset card declares MIT and shows 285 rows in the current viewer. It contains short scenario-based dialogues in casual Indonesian.
- Limitations: small, narrow scenario coverage; one dominant casual tone; visible examples include specific businesses/places and health-related conversation content. The card describes the data as manually authored with LLM assistance, but detailed provenance and review of generated content are still needed.
- GPIT suitability: possible small supplementary SFT/evaluation candidate after confirming creator rights, generation workflow, factuality, privacy, and MIT terms. Not a primary general conversation corpus.
- Status: **not approved**.

## Sources not selected for the first GPIT corpus

### SEACrowd Indonesiannmt

- Source: https://huggingface.co/datasets/SEACrowd/indonesiannmt
- Declared license: CC BY-NC-SA 4.0.
- It contains monolingual and bilingual language data and is tagged for machine translation/self-supervised pretraining.
- The non-commercial condition may conflict with later project use, and source-level permissions still need review. Do not include it in the initial training manifest unless a qualified adult confirms that the exact intended use complies with all conditions.
- Status: **deferred**.

### Deddy Indonesia-dataset-2023

- Source: https://huggingface.co/datasets/Deddy/Indonesia-dataset-2023
- Although the repository currently labels it MIT, its visible examples are predominantly short algebra exercises and answers.
- This does not match GPIT's goal of learning broad, natural human conversation. A repository license label also needs to be reconciled with the rights and provenance of the underlying records.
- Status: **excluded from GPIT's general conversational training plan**.

## Recommended next order

1. Have a qualified adult review the Indonesian Wikipedia subset's CC BY-SA 4.0 obligations and record a decision with private evidence.
2. If approved, obtain the dataset through its official repository, preserve the per-record source metadata, run GPIT's dataset audit, and measure actual words/tokens after deduplication.
3. Keep searching for broad Indonesian prose sources with clear training permissions. Do not combine unrelated datasets merely to reach a one-million-word target.
4. For conversational SFT, prioritize a separately licensed text conversation corpus with explicit model-training permission. Audio-only data is not a substitute for text transcripts.
5. Keep all candidates unapproved until the human review is complete. The GPIT audit tool checks metadata and file structure; it does not make legal decisions.
