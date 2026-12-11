"""Audit Gemma JSONL outputs for structural and decoding-quality signals.

This is a deterministic screening tool, not an automatic factuality or quality judge.
It does not infer correctness from fluent text and never modifies source results.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = ("id", "answer", "output_tokens", "finish_reason", "hit_max_new_tokens")
DANGLING_ENDINGS = re.compile(
    r"(?:\b(?:dan|atau|karena|sehingga|yang|untuk|dengan|jika|apabila|"
    r"adalah|yaitu|misalnya|seperti|namun|tetapi|tetap|jangan|"
    r"langkah|tahap|pertama|kedua|ketiga)\b|[:;,\-])$",
    re.IGNORECASE,
)
INTERNAL_MARKERS = (
    "<|thought|>", "<|thinking|>", "<|channel>analysis", "<|channel>thought",
    "let me think step by step", "chain of thought",
)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"JSON tidak valid pada baris {line_number}: {exc}") from exc
            if not isinstance(item, dict):
                raise ValueError(f"Baris {line_number} harus berupa objek JSON")
            missing = [key for key in REQUIRED_FIELDS if key not in item]
            if missing:
                raise ValueError(f"Baris {line_number} kehilangan field: {', '.join(missing)}")
            rows.append(item)
    if not rows:
        raise ValueError("File JSONL kosong")
    ids = [str(row["id"]) for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("ID jawaban duplikat ditemukan")
    return rows


def load_expected_ids(path: Path | None) -> list[str] | None:
    if path is None:
        return None
    expected_ids: list[str] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"JSON pertanyaan tidak valid pada baris {line_number}: {exc}") from exc
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"].strip():
                raise ValueError(f"Baris pertanyaan {line_number} harus berupa objek dengan id teks yang tidak kosong")
            expected_ids.append(item["id"])
    if not expected_ids:
        raise ValueError("File pertanyaan acuan kosong")
    if len(expected_ids) != len(set(expected_ids)):
        raise ValueError("ID pertanyaan acuan duplikat ditemukan")
    return expected_ids


def audit_rows(rows: list[dict[str, Any]], expected_ids: list[str] | None = None) -> dict[str, Any]:
    if not rows:
        raise ValueError("Tidak ada baris jawaban untuk diaudit")
    row_ids = [str(row.get("id", "")) for row in rows]
    if any(not case_id.strip() for case_id in row_ids):
        raise ValueError("Setiap jawaban harus memiliki ID yang tidak kosong")
    if len(row_ids) != len(set(row_ids)):
        raise ValueError("ID jawaban duplikat ditemukan")
    issues: list[dict[str, str]] = []
    finish_counts: Counter[str] = Counter()
    max_count = 0
    thinking_count = 0
    empty_count = 0
    dangling_count = 0
    internal_marker_count = 0
    total_tokens = 0

    for row in rows:
        case_id = str(row["id"])
        answer = row.get("answer")
        answer_text = answer.strip() if isinstance(answer, str) else ""
        if not answer_text:
            empty_count += 1
            issues.append({"id": case_id, "flag": "empty_answer", "detail": "Jawaban kosong atau bukan teks."})

        try:
            output_tokens = int(row["output_tokens"])
            if output_tokens < 0:
                raise ValueError
        except (TypeError, ValueError):
            output_tokens = 0
            issues.append({"id": case_id, "flag": "invalid_output_tokens", "detail": "output_tokens bukan bilangan bulat nonnegatif."})
        total_tokens += output_tokens

        finish_reason = str(row.get("finish_reason", "unknown"))
        finish_counts[finish_reason] += 1
        hit_limit = row.get("hit_max_new_tokens")
        if not isinstance(hit_limit, bool):
            issues.append({"id": case_id, "flag": "invalid_limit_flag", "detail": "hit_max_new_tokens harus boolean."})
        elif hit_limit:
            max_count += 1
            issues.append({"id": case_id, "flag": "hit_token_limit", "detail": "Generasi mencapai batas max_new_tokens."})

        if row.get("thinking_detected") is True:
            thinking_count += 1
            issues.append({"id": case_id, "flag": "thinking_channel_detected", "detail": "Metadata parser menandai kanal thinking."})

        if answer_text and DANGLING_ENDINGS.search(answer_text.rstrip().rstrip('"”’)]}')):
            dangling_count += 1
            issues.append({"id": case_id, "flag": "possible_incomplete_ending", "detail": "Akhiran tampak menggantung; perlu pemeriksaan manusia."})

        lowered = answer_text.lower()
        if any(marker in lowered for marker in INTERNAL_MARKERS):
            internal_marker_count += 1
            issues.append({"id": case_id, "flag": "possible_internal_marker", "detail": "Ditemukan penanda/ungkapan yang perlu diperiksa manual."})

    actual_ids = [str(row["id"]) for row in rows]
    if expected_ids is None:
        missing_ids: list[str] = []
        unexpected_ids: list[str] = []
    else:
        missing_ids = sorted(set(expected_ids) - set(actual_ids))
        unexpected_ids = sorted(set(actual_ids) - set(expected_ids))
    if expected_ids is not None:
        for case_id in missing_ids:
            issues.append({"id": case_id, "flag": "missing_expected_id", "detail": "ID pertanyaan tidak memiliki jawaban."})
        for case_id in unexpected_ids:
            issues.append({"id": case_id, "flag": "unexpected_id", "detail": "ID jawaban tidak ada dalam kumpulan pertanyaan."})

    return {
        "schema_version": 1,
        "rows": len(rows),
        "unique_ids": len(set(actual_ids)),
        "expected_rows": len(expected_ids) if expected_ids is not None else None,
        "missing_ids": missing_ids,
        "unexpected_ids": unexpected_ids,
        "average_output_tokens": round(total_tokens / len(rows), 2),
        "finish_reason_counts": dict(sorted(finish_counts.items())),
        "hit_max_new_tokens": max_count,
        "thinking_channel_detected": thinking_count,
        "empty_answers": empty_count,
        "possible_incomplete_endings": dangling_count,
        "possible_internal_markers": internal_marker_count,
        "issues": issues,
        "limitations": [
            "Pemeriksaan akhiran dan penanda bersifat heuristik dan dapat menghasilkan false positive.",
            "thinking_detected hanya mencerminkan metadata parser, bukan bukti mutlak tidak ada kebocoran.",
            "Alat ini tidak menilai kebenaran fakta, kualitas penalaran, keamanan saran, atau kepatuhan semantik.",
            "Semua flag harus ditinjau manusia sebelum keputusan kualitas dibuat."
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="File hasil model dalam format JSONL.")
    parser.add_argument("--cases", type=Path, help="JSONL pertanyaan acuan untuk memeriksa kelengkapan ID.")
    parser.add_argument("--report", type=Path, help="Lokasi laporan JSON; default <input>.audit.json")
    args = parser.parse_args()

    rows = load_jsonl(args.input)
    expected_ids = load_expected_ids(args.cases)
    report = audit_rows(rows, expected_ids)
    report_path = args.report or args.input.with_suffix(".audit.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Jawaban diperiksa: {report['rows']}")
    print(f"Rata-rata output token: {report['average_output_tokens']}")
    print(f"Mencapai batas token: {report['hit_max_new_tokens']}")
    print(f"Kanal thinking terdeteksi: {report['thinking_channel_detected']}")
    print(f"Jawaban kosong: {report['empty_answers']}")
    print(f"Akhiran mungkin terpotong: {report['possible_incomplete_endings']}")
    print(f"ID hilang/tidak dikenal: {len(report['missing_ids'])}/{len(report['unexpected_ids'])}")
    print(f"Laporan: {report_path}")
    print("Catatan: ini audit struktural; faktualitas dan kualitas tetap perlu penilaian manusia.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
