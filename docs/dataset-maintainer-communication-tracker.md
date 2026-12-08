# GPIT dataset-maintainer communication tracker

**Purpose:** Track clarification requests and evidence received for the six source groups declared by `sansaks/dataset_indonesia`.

**Current project state:** All six requests are reported by the project owner as sent. The sending dates and public discussion/email references have not yet been independently recorded in this repository. No maintainer response or legal approval is verified by this tracker. **All six source groups remain HOLD and must stay excluded from training.**

This is an administrative evidence log, not legal advice or a legal determination. A sent message is not permission. A maintainer reply is evidence to review, not automatic approval.

## Communication status

| # | Source group | Official project page / contact route | Request status | Sent date (UTC) | Response status | Evidence reference |
|---|---|---|---|---|---|---|
| 1 | Azzindani / Indonesian_Regulation_QA | https://huggingface.co/datasets/Azzindani/Indonesian_Regulation_QA | Reported sent by project owner; not independently verified | Not recorded | No response recorded | Add public discussion URL or private evidence reference |
| 2 | Mendeley SNLI Indo | https://data.mendeley.com/datasets/k4tjhzs2gd/1 | Reported sent by project owner; not independently verified | Not recorded | No response recorded | Add sent-email record/private evidence reference |
| 3 | IndoNLP Cendol Collection v2 | https://huggingface.co/datasets/indonlp/cendol_collection_v2 | Reported sent by project owner; not independently verified | Not recorded | No response recorded | Add public discussion URL or private evidence reference |
| 4 | indonesian-nlp / wikipedia-id | https://huggingface.co/datasets/indonesian-nlp/wikipedia-id | Reported sent by project owner; not independently verified | Not recorded | No response recorded | Add public discussion URL or private evidence reference |
| 5 | Synthetic records / `project_synthetic_generator` label | https://huggingface.co/datasets/sansaks/dataset_indonesia | Reported sent by project owner; not independently verified | Not recorded | No response recorded | Add public discussion URL or private evidence reference; ask maintainer to identify actual generator |
| 6 | sabilmakbar / indo_wiki | https://huggingface.co/datasets/sabilmakbar/indo_wiki | Reported sent by project owner; not independently verified | Not recorded | No response recorded | Add public discussion URL or private evidence reference |

> Do not interpret “No response recorded” as proof that no response exists. It means no response has been documented in this repository yet.

## What to record when a response arrives

Create or update one entry per source with:

- Date received (UTC).
- Public response URL, if the response is public.
- If private, a non-sensitive evidence reference only. Keep the actual email, attachments, signatures, private contact details, and confidential documents in an access-controlled location outside Git.
- Exact dataset release/commit, files, split, and subset the response addresses.
- Whether the respondent is authorized to clarify the relevant rights.
- Upstream sources, license texts/versions, attribution, share-alike, privacy/consent, and any restrictions identified.
- Whether the response explicitly addresses downloading, preprocessing, tokenization, model training, evaluation, checkpoint storage, and intended checkpoint distribution.
- Remaining questions and conflicts requiring follow-up.

Never paste private correspondence, personal data, credentials, or confidential legal documents into this public repository.

## Review outcomes

Only a qualified adult reviewer with relevant licensing/legal competence may record a rights decision after reviewing the original terms and evidence.

| Outcome | Meaning | Training |
|---|---|---|
| HOLD | Missing, conflicting, incomplete, or unreviewed evidence | Prohibited |
| APPROVED WITH CONDITIONS | Exact subset and permitted purpose have been reviewed; conditions are documented | Only the recorded subset/purpose and conditions |
| REJECTED | Rights or provenance are inadequate or incompatible | Prohibited |

A response from a maintainer, a dataset-card license badge, an automated audit, or a successful test does not by itself change a source's status.

## Per-source review record

Copy this block for each source when evidence is received:

```text
Source group:
Exact dataset URL:
Exact release / immutable commit:
Exact files and split:
Request sent date (UTC):
Response received date (UTC):
Public response URL or private evidence reference:
Respondent and authority to clarify rights:
Underlying sources / rights holders:
License identifier and version:
Training permission evidence:
Checkpoint storage / distribution scope:
Attribution / notice / share-alike obligations:
Privacy / consent review:
Unresolved questions:
Qualified adult reviewer reference and role:
Decision: HOLD / APPROVED WITH CONDITIONS / REJECTED
Exact approved subset and purpose (if applicable):
Conditions and review date:
```

## Next actions

1. Add the actual sent dates and discussion/email references when available.
2. Monitor the six official channels and record each response without publishing private correspondence.
3. Compare every response with the exact upstream license texts and source provenance.
4. Keep unresolved subsets on HOLD and exclude them from pretraining and conversational fine-tuning.
5. Only after a qualified adult reviewer records a scoped decision may the corresponding local, untracked data manifest entry be considered for approval.

## Related controls

- `docs/dataset-clarification-and-evidence-packet.md`
- `docs/dataset-maintainer-clarification-messages.md`
- `docs/dataset-rights-review-gate.md`
- `docs/dataset-source-review.md`
- `docs/dataset-candidate-register.md`
- `tests/test_data_approval.py`
