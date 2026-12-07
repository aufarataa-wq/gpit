# Streaming JSONL source partitioner

The partitioner is an intake utility, not an approval or training command.

## Safety properties

- Requires an explicit source identity in `source_name`, `source`, or `provenance.source_name`.
- Writes each valid input line byte-for-byte into a source-specific review bucket.
- Separates `train` from `validation`; unknown split labels go to `unclassified`, never to the training split.
- Sends malformed JSON, non-object rows, and rows without source identity to `rejects.jsonl`.
- Reports record and word counts per source and split.
- Does not edit `data/manifest.json`, set `approved`, or change training authorization.
- Requires an output path containing `quarantine`, `review`, or `dataset-review`, and refuses paths under training-related directories.

Word counts include string values under common text fields (`text`, `content`, `prompt`, `response`, `completion`, `instruction`, `output`) and message content. Counts are lexical estimates, not tokenizer token counts.

## Usage

Dry run (default, no output files are created):

```bash
python -m gpit.partition_data --input /path/to/mixed.jsonl --output data/quarantine/review
```

Write review-only buckets:

```bash
python -m gpit.partition_data --input /path/to/mixed.jsonl --output data/quarantine/review --write
```

Multiple input shards can be supplied after `--input`. Run only on locally obtained files whose provenance is recorded. Do not add resulting files to the training manifest. Legal review and explicit source approval remain separate requirements.
