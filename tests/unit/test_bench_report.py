# SPDX-License-Identifier: Apache-2.0
from copy import deepcopy

from lodestone.bench.evalset import CATEGORIES
from lodestone.bench.report import render_markdown, report_payload


def _run(*, p50_ms: float = 1.0, index_seconds: float = 1.25) -> dict[str, object]:
    metrics = {
        "recall@1": 0.5,
        "recall@5": 1.0,
        "recall@10": 1.0,
        "recall@20": 1.0,
        "mrr": 0.5,
        "ndcg@10": 0.693426,
    }
    per_category = {
        category: {"recall@10": 1.0, "mrr": 1.0, "ndcg@10": 1.0} for category in CATEGORIES
    }
    return {
        "generated_at": "2026-01-02T00:00:00+00:00",
        "config_hash": "aa" * 32,
        "corpus_hash": "bb" * 32,
        "versions": {"lodestone": "0.1.0.dev0"},
        "embedder": "hash",
        "strategies": [
            {
                "name": "classic-rag",
                "status": "ok",
                "skipped_reason": None,
                "metrics": metrics,
                "by_category": per_category,
                "index_seconds": index_seconds,
                "index_bytes": 4096,
                "in_tokens": 0,
                "out_tokens": 0,
                "usd": 0.0,
                "p50_ms": p50_ms,
                "p95_ms": 2.0,
                "p99_ms": 3.0,
            }
        ],
        "failures": [],
    }


def _deterministic_body(markdown: str) -> str:
    lines = markdown.splitlines()
    rest = lines[2:]
    kept: list[str] = []
    skipping = False
    for line in rest:
        if line.startswith("## Timing (non-deterministic)"):
            skipping = True
            continue
        if skipping:
            if line.startswith("## "):
                skipping = False
            else:
                continue
        kept.append(line)
    return "\n".join(kept)


def test_deterministic_body_identical_across_runs() -> None:
    first = render_markdown(report_payload(_run(p50_ms=1.0, index_seconds=1.25)))
    second = render_markdown(report_payload(deepcopy(_run(p50_ms=99.0, index_seconds=9.5))))
    assert "## Timing (non-deterministic)" in first
    assert _deterministic_body(first) == _deterministic_body(second)
    body = _deterministic_body(first)
    assert "p50_ms" not in body
    assert "index_s" not in body
