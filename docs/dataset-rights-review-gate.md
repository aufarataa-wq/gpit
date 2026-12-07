# GPIT dataset rights and provenance review gate

This checklist is a project-control document, not legal advice and not a legal clearance. Automated tools can validate records and metadata; they cannot decide whether a license, consent, privacy basis, or upstream right is legally sufficient. A qualified adult reviewer must make and document the rights decision before any data is approved for training.

## Evidence matrix

| Candidate | Declared repository license | Record/source traceability visible in published description | Upstream rights independently established? | Training permission explicit? | Fit for GPIT | Intake decision |
|---|---|---|---|---|---|---|
| apricitea Indonesian Wikipedia subset | CC BY-SA 4.0 | Stronger: source URL, revision ID, retrieval time, record license | Not yet independently reviewed for GPIT's intended distribution | Wikipedia license permits reuse subject to conditions; model-training/distribution implications need adult review | Broad factual prose; small | Hold for review |
| sabilmakbar/indo_wiki | CC BY-SA 3.0 and GFDL declared | URL/title/text; revision-level provenance needs confirmation | Not yet | Not yet confirmed for exact use and distribution | Large encyclopedic corpus | Hold for review |
| Cleanesia | CC0-1.0 declared at repository level | Mixed domains and named source families; record-level source evidence must be inspected | No; mixed upstream rights remain unresolved | No blanket permission established | Large broad text, mixed legal/news/web | Hold; split by source, exclude unresolved records |
| sansaks/dataset_indonesia | `other` | Source URL, source record ID, source version and source-license-evidence fields described | No; several upstream families require separate review | No blanket permission established | Mixed text, some dialogues and instruction data | Hold; do not ingest as one source |
| DataHive conversations sample | CC BY 4.0 declared | Audio sample and participant metadata | Participant consent is claimed by publisher; exact scope needs confirmation | Claimed for AI model training, but text transcription reuse is not established | Audio, not ready text SFT | Hold; written clarification needed |
| IndoToD | CC BY-SA 4.0 declared | Dataset/repository provenance; upstream CamRest/SMD terms need review | No | Not yet confirmed for all upstream material | Narrow task dialogues | Hold |
| Indonesian dialogue scenarios | MIT declared | Scenario rows; authoring and LLM-assistance details need confirmation | No independent review | Creator rights and generated-content provenance need confirmation | Small supplementary casual dialogue | Hold |

## Required evidence before approval

For every proposed source or separable subset, retain a review record containing:

1. Exact dataset URL, immutable revision/commit, download date, file names, and cryptographic hashes.
2. Full license text and the license attached to the underlying records, not only the hosting repository.
3. Source-level and, where available, record-level origin, author/rights holder, retrieval method, and revision identifier.
4. Written evidence that the rights cover the intended actions: downloading, preprocessing, filtering, tokenization, model training, evaluation, checkpoint storage, and any planned model or dataset distribution.
5. Attribution, notice, share-alike, non-commercial, no-derivatives, database-right, and other conditions that may apply.
6. Consent and privacy review, including personal information, sensitive data, minors' data, and removal/retention requirements.
7. A clear decision: approved, approved with restrictions, or rejected. Record the reviewer identity, role, date, exact subset, permitted purpose, and evidence location.

Do not put private legal documents, personal data, credentials, or confidential contact details in the public repository. Store only a non-sensitive evidence reference and a concise decision summary there.

## Mandatory GPIT intake rules

- Keep `approved: false` until the review above is complete.
- Use separate manifest entries for separate upstream licenses, source families, and purposes.
- Do not mark a mixed-source corpus as approved as a whole merely because its repository card has a license label.
- Exclude unresolved records instead of assuming they are free to use.
- Keep validation/evaluation records separate from training records to avoid contamination.
- Count words and tokenizer tokens after rights filtering, deduplication, language filtering, and quality filtering. A publisher's raw token count is not a verified one-million-word count.
- Keep pretraining prose and conversational SFT data separate. Encyclopedic text does not teach natural dialogue by itself.
- Run `python -m gpit.audit_data --manifest data/manifest.json` before training, but do not treat a passing audit as legal approval.
- The training loader must continue to reject sources whose approval metadata is missing or incomplete.

## Approval record template

Use this structure in a private review record. Do not fill it with guesses or placeholders and do not mark a source approved until the reviewer has actually checked the evidence.

| Field | Required value |
|---|---|
| Dataset and exact subset | Exact name, files, split, immutable revision |
| Origin and rights holder | Verifiable source and rights holder |
| License | Exact license identifier and full-text evidence |
| Training permission | Evidence covering the intended model-training use |
| Distribution conditions | Attribution, share-alike, commercial/non-commercial, notices |
| Privacy and consent | Documented review and restrictions |
| Purpose | `pretraining` or `conversational_sft` |
| Reviewer | Qualified adult reviewer and role |
| Decision | `approved`, `restricted`, or `rejected` |
| Evidence reference | Non-sensitive location/reference to reviewed evidence |
| Date and scope | Date plus exact approved subset and permitted scope |

A source approved for one purpose or subset is not automatically approved for another purpose, a different revision, redistribution of the raw data, or a different model deployment.
