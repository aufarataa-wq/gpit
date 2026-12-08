# GPIT — Draft Communications to Dataset Maintainers

**Purpose:** Copy-ready clarification requests for an adult project supervisor to review and send to the maintainers or rights holders of the six candidate source groups in `sansaks/dataset_indonesia`.

**Status:** The project owner reports that all six clarification requests have been sent. The exact sent dates and message URLs have not yet been independently recorded in the repository, and no maintainer response or legal approval is verified here. All six source groups remain **HOLD** and are not approved for training. Track communications in [the dataset-maintainer communication tracker](dataset-maintainer-communication-tracker.md).

## Communication status

The six requests are reported as sent by the project owner. This document does not independently prove delivery, receipt, or a maintainer response. Add dates and public response links to `docs/dataset-maintainer-communication-tracker.md` as they become available. Keep private correspondence outside Git.

## Instructions for the adult sender

1. Verify the recipient through the dataset's official repository, dataset card, or institutional page. Use a public project contact channel; do not guess email addresses or contact personal accounts found elsewhere.
2. Before sending, fill in the exact release/commit, file paths, and subset under review. If these are not yet pinned, ask the maintainer to identify the relevant release first.
3. Send only the message for the relevant source. Do not imply that the project already has permission or that a reply will automatically authorize use.
4. Keep private correspondence and personal contact details out of this public repository. Store any reply securely and record only a non-sensitive evidence reference here.
5. A qualified adult reviewer must assess the reply and applicable license texts before any source can leave HOLD. A maintainer response is evidence, not legal clearance.

Suggested subject prefix: **GPIT research project — dataset provenance and license clarification**

---

## 1. Azzindani / Indonesian_Regulation_QA

**Suggested subject:** Clarification of license scope and underlying sources — Indonesian_Regulation_QA

Hello,

I am conducting a preliminary rights and provenance review of the Indonesian_Regulation_QA dataset before considering whether any portion could be used in a small language-model research project.

Could you please clarify the following for the exact release and files that are publicly distributed?

1. Which government portals, official documents, and source versions were used to create each included subset?
2. Does the Apache-2.0 notice apply only to the repository's code and original project materials, or is there documentation explaining the rights status of the extracted regulation text, question templates, and generated question-answer pairs as well?
3. Were any third-party annotations, summaries, translations, or generated materials incorporated? If so, what are their sources and terms?
4. Are there attribution, source-portal terms, database-related conditions, or notices that downstream users should preserve?
5. Is there an immutable release/commit and file list that identifies the exact data covered by the published license information?

The activities being evaluated separately are downloading, preprocessing, filtering, tokenization, model training, evaluation, checkpoint storage, and possible checkpoint distribution. I am not assuming that a repository license necessarily covers every underlying source.

Links to authoritative documentation or a source-by-source explanation would be very helpful. If any subset has unclear or different terms, please identify it so it can remain excluded.

Thank you for your time.

Regards,  
[Adult sender name / project contact]

---

## 2. Mendeley SNLI Indo

**Suggested subject:** Clarification of translation rights and upstream license obligations — SNLI Indo

Hello,

I am reviewing the provenance and reuse conditions of the Mendeley SNLI Indo dataset before considering any use in a language-model research project.

The dataset's displayed license information and the upstream Stanford SNLI materials appear to require a closer rights-chain review. Could you please clarify:

1. Who created the Indonesian translation, and who holds or controls the relevant rights in that translation?
2. What permission or license was granted for the translated records, and where is the authoritative license statement for the exact release?
3. How should users reconcile the dataset's CC BY 4.0 statement with the upstream SNLI materials' CC BY-SA 4.0 terms and any third-party material notices, including Flickr30k-related material where applicable?
4. Which attribution, share-alike, notice, and downstream redistribution obligations apply to the translated dataset and any adaptations?
5. Does the documented permission address machine-learning training, checkpoint storage, and the intended form of checkpoint distribution, or should those activities be assessed separately?
6. Which exact version, files, and upstream components were incorporated into the release?

If the dataset contains subsets with different provenance or terms, please identify them separately. We will keep any unresolved subset excluded.

Thank you for helping clarify the documentation.

Regards,  
[Adult sender name / project contact]

---

## 3. IndoNLP Cendol Collection v2

**Suggested subject:** Request for component-level provenance and license mapping — Cendol Collection v2

Hello,

I am reviewing the provenance and license conditions of IndoNLP Cendol Collection v2 before considering whether a subset could be used in a language-model research project.

For the specific release and selected records under review, could you please provide:

1. The names and versions of the component datasets represented in the release.
2. A record-level or subset-level mapping from the selected records to their original datasets and license terms. If record-level mapping is unavailable, please describe the most precise mapping that can be supplied.
3. Any component datasets with non-commercial, research-only, attribution, share-alike, privacy, or other restrictions.
4. Documentation of transformations used to create the multi-turn or conversational format, including whether the transformation changes any applicable downstream obligations.
5. The immutable release/commit, exact file paths, and source manifest for the relevant records.
6. Any guidance the maintainers provide on whether the documented permissions cover preprocessing, machine-learning training, checkpoint storage, and checkpoint distribution.

A top-level license alone may not describe every upstream component, so a component-level explanation would help us avoid including records with unresolved terms.

Thank you for your time.

Regards,  
[Adult sender name / project contact]

---

## 4. indonesian-nlp / wikipedia-id

**Suggested subject:** Clarification of Wikimedia snapshot and attribution provenance — wikipedia-id

Hello,

I am reviewing the provenance and license-compliance information for the indonesian-nlp/wikipedia-id dataset before considering it for a language-model research project.

Could you please clarify:

1. Which Wikimedia dump or other upstream snapshot was used, including its exact date or identifier?
2. Which repository release/commit and files correspond to that snapshot?
3. Are article URLs, revision IDs, author/contributor attribution data, and license notices retained in the dataset or available through a reproducible mapping?
4. Which license version and notices do you identify as applicable to the exact distributed files?
5. What attribution and share-alike approach do you document for redistribution or derivative datasets?
6. Are there any transformations, filters, or added materials that have separate provenance or terms?
7. Do you provide guidance on how downstream users should assess model training, checkpoint storage, and any intended checkpoint distribution under the applicable terms?

Links to the exact source snapshot and authoritative compliance documentation would be especially useful. Any subset without sufficient provenance will remain excluded from our review.

Thank you.

Regards,  
[Adult sender name / project contact]

---

## 5. project_synthetic_generator

**Suggested subject:** Evidence request for CC0 dedication and synthetic-data provenance

Hello,

I am reviewing the provenance and rights information for the synthetic examples attributed to project_synthetic_generator before considering whether they could be used in a language-model research project.

Could you please clarify:

1. Who created the examples, and who had authority to dedicate the relevant rights under CC0-1.0?
2. Does the CC0 statement apply to every generated record in the dataset, or only to the generator code, repository, or selected outputs?
3. Which generator version, model, and generation settings were used, and where can their applicable terms be reviewed?
4. Were prompts, templates, or source materials based on third-party datasets, copyrighted works, personal data, or other material with separate conditions?
5. Are provenance fields available for each record or generation batch, including generator model/version, generation date, and source-material references?
6. Which immutable release/commit and exact files correspond to the examples?
7. Is there documentation addressing the intended downstream uses, including model training and checkpoint distribution?

If the examples came from different generation pipelines or source materials, please identify those groups separately. We will exclude any group whose rights and provenance cannot be established.

Thank you for your help.

Regards,  
[Adult sender name / project contact]

---

## 6. sabilmakbar / indo_wiki

**Suggested subject:** Clarification of source snapshot and CC BY-SA / GFDL notices — indo_wiki

Hello,

I am reviewing the provenance and license-compliance information for sabilmakbar/indo_wiki before considering any use in a language-model research project.

The repository information refers to CC BY-SA 3.0 and GFDL. Could you please clarify the following for the exact release and files?

1. Which Wikimedia dump, upstream revision range, or other source snapshot was used?
2. Which license applies to each component or file, and why are both CC BY-SA 3.0 and GFDL identified?
3. Are article URLs, revision IDs, contributor attribution information, and required license notices retained or recoverable?
4. What attribution, share-alike, notice, and redistribution requirements do you identify for the dataset and any adapted versions?
5. Were any non-Wikipedia sources or separately licensed materials added?
6. Which immutable commit/release and exact files correspond to the dataset snapshot?
7. Is there any maintainer guidance or authoritative documentation relevant to preprocessing, machine-learning training, checkpoint storage, and intended checkpoint distribution?

We are not assuming that the dataset's repository-level notice resolves every downstream question. If different subsets have different terms, please identify them separately.

Thank you for your time.

Regards,  
[Adult sender name / project contact]

---

## 7. Follow-up if there is no response

**Suggested subject:** Follow-up: dataset provenance and license documentation

Hello,

I am following up on my earlier request for clarification about [DATASET NAME], specifically the provenance and license scope for [EXACT RELEASE / FILES].

If you are not the appropriate contact, could you point me to the project maintainer or rights holder responsible for this material? If the requested information is already documented, a link to the relevant authoritative page is sufficient.

We will keep the affected subset excluded while the provenance and terms remain unresolved.

Thank you.

Regards,  
[Adult sender name / project contact]

---

## 8. Response record template

Complete one record for each source. Keep private messages and personal data outside the public repository.

| Field | Record |
|---|---|
| Source group | |
| Official contact page/channel verified by | |
| Adult sender | |
| Date sent (UTC) | |
| Exact release/commit and files asked about | |
| Response received (date) | |
| Public documentation links | |
| Non-sensitive evidence reference | |
| Unresolved questions | |
| Qualified adult reviewer and role | |
| Review outcome | HOLD / APPROVED WITH CONDITIONS / REJECTED |
| Exact approved subset and permitted purpose, if any | |
| Conditions and review date | |

## 9. Current project guardrails

- All six source groups remain **HOLD** until a documented review decision is made for the exact subset.
- Do not change approval flags, training manifests, or data gates based on sending a message or receiving an informal reply.
- Do not begin pretraining or conversational fine-tuning on these candidate sources while they remain on HOLD.
- Keep validation/decontamination data separate from training data.
- Do not upload confidential correspondence, private contact details, or personal data to this repository.
- A qualified adult reviewer should assess the complete evidence and applicable legal terms. These drafts are administrative clarification requests, not legal advice or a substitute for that review.
