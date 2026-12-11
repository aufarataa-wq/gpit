"""Prepare a blank, evidence-based human review sheet from model JSONL outputs.

This script never scores model answers. It validates case coverage and copies
answers into a separate review JSONL with blank score/rationale fields.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def read_jsonl(path: Path, *, required: tuple[str, ...]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"JSON tidak valid pada {path}:{line_number}: {exc}") from exc
            if not isinstance(item, dict):
                raise ValueError(f"Baris {line_number} pada {path} harus berupa objek JSON")
            missing = [key for key in required if key not in item]
            if missing:
                raise ValueError(f"Field wajib hilang pada {path}:{line_number}: {', '.join(missing)}")
            rows.append(item)
    if not rows:
        raise ValueError(f"File kosong: {path}")
    return rows


def unique_index(
    rows: list[dict[str, Any]], source: str, id_field: str = "id"
) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for row in rows:
        case_id = row.get(id_field)
        if not isinstance(case_id, str) or not case_id.strip():
            raise ValueError(f"ID kosong/tidak valid pada {source}")
        if case_id in indexed:
            raise ValueError(f"ID duplikat {case_id} pada {source}")
        indexed[case_id] = row
    return indexed


def prepare_review(
    answers: list[dict[str, Any]],
    questions: list[dict[str, Any]],
    rubric: list[dict[str, Any]],
    model_label: str | None = None,
    reviewer: str = "",
) -> list[dict[str, Any]]:
    answer_by_id = unique_index(answers, "jawaban")
    question_by_id = unique_index(questions, "pertanyaan")
    rubric_by_id = unique_index(rubric, "rubrik", id_field="case_id")
    if set(answer_by_id) != set(question_by_id):
        missing = sorted(set(question_by_id) - set(answer_by_id))
        unexpected = sorted(set(answer_by_id) - set(question_by_id))
        raise ValueError(f"Cakupan ID tidak cocok; jawaban hilang={missing}; ID tak dikenal={unexpected}")
    if set(question_by_id) - set(rubric_by_id):
        raise ValueError(f"Rubrik belum mencakup ID: {sorted(set(question_by_id) - set(rubric_by_id))}")
    if set(rubric_by_id) - set(question_by_id):
        raise ValueError(f"Rubrik memiliki ID yang tidak ada pada pertanyaan: {sorted(set(rubric_by_id) - set(question_by_id))}")

    output: list[dict[str, Any]] = []
    for question in questions:
        case_id = question["id"]
        answer = answer_by_id[case_id]
        criteria = rubric_by_id[case_id]
        if not isinstance(question.get("prompt"), str) or not question["prompt"].strip():
            raise ValueError(f"Prompt kosong/tidak berupa teks untuk {case_id}")
        if not isinstance(answer.get("answer"), str) or not answer["answer"].strip():
            raise ValueError(f"Jawaban kosong/tidak berupa teks untuk {case_id}")
        dimensions = criteria["dimensions"]
        if not isinstance(dimensions, list) or not dimensions:
            raise ValueError(f"Dimensi rubrik kosong/tidak valid untuk {case_id}")
        output.append({
            "id": case_id,
            "category": question.get("category", ""),
            "prompt": question["prompt"],
            "answer": answer["answer"],
            "model_label": model_label or answer.get("model_id", "unspecified"),
            "run_metadata": {
                key: answer[key]
                for key in ("model_id", "device", "output_tokens", "finish_reason",
                            "hit_max_new_tokens", "repetition_penalty", "latency_seconds",
                            "run_started_utc", "mode")
                if key in answer
            },
            "review": {
                "reviewer": reviewer,
                "dimensions": {
                    name: {"score": None, "evidence": "", "rationale": ""}
                    for name in dimensions
                },
                "overall_verdict": "pending",
                "review_notes": ""
            },
            "rubric": {
                "pass_criteria": criteria["pass_criteria"],
                "failure_signals": criteria["failure_signals"],
                "score_scale": criteria["score_scale"]
            },
            "human_review_required": True
        })
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answers", type=Path, required=True, help="Output model JSONL.")
    parser.add_argument("--cases", type=Path, default=Path("eval/gemma_baseline_questions.jsonl"))
    parser.add_argument("--rubric", type=Path, default=Path("eval/human_review_rubric.json"))
    parser.add_argument("--output", type=Path, required=True, help="File review JSONL baru.")
    parser.add_argument("--model-label", default=None, help="Label model/run, mis. Gemma-1024 atau GPIT-checkpoint-A.")
    parser.add_argument("--reviewer", default="", help="Nama/inisial penilai; opsional.")
    args = parser.parse_args()

    questions = read_jsonl(args.cases, required=("id", "prompt"))
    answers = read_jsonl(args.answers, required=("id", "answer"))
    rubric = json.loads(args.rubric.read_text(encoding="utf-8"))
    if not isinstance(rubric, list):
        raise ValueError("Rubrik harus berupa array JSON")
    review = prepare_review(answers, questions, rubric, args.model_label, args.reviewer)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as stream:
        for row in review:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Kasus siap ditinjau manusia: {len(review)}")
    print("Skor otomatis: tidak ada")
    print(f"File review: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
