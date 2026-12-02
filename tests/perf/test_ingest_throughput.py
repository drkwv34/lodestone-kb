# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import platform
import time
from pathlib import Path

import pytest

from lodestone.config import Config, Embed, Retrieval, Source
from lodestone.ingest.pipeline import sync
from lodestone.storage.db import open_database
from lodestone.workspace import initialise

NFR_002_MIN_RECORDS_PER_S = 200.0
PERF_N = 20_000
SMOKE_N = 2_000


def _machine() -> str:
    return (
        f"{platform.system()} {platform.release()} {platform.machine()} "
        f"python {platform.python_version()}"
    )


def _write_corpus(root: Path, count: int) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for index in range(count):
        (root / f"{index}.txt").write_text(
            f"document {index} token_{index % 50}\n", encoding="utf-8"
        )


def _ingest_rate(tmp_path: Path, count: int) -> tuple[float, int, float, int]:
    root = tmp_path / "corpus"
    _write_corpus(root, count)
    initialise(tmp_path)
    config = Config(
        sources=[Source(name="perf", kind="files", path=root)],
        retrieval=Retrieval(lanes=["fts_raw"]),
        embed=Embed(provider="none"),
    )
    config.workspace.db_path = tmp_path / ".lodestone" / "index.db"
    connection = open_database(config.workspace.db_path)
    try:
        start = time.perf_counter()
        report = sync(connection, config)
        elapsed = time.perf_counter() - start
        rate = report.processed / elapsed if elapsed else 0.0
        records = int(
            connection.execute("SELECT count(*) FROM records WHERE tombstoned=0").fetchone()[0]
        )
        return rate, report.processed, elapsed, records
    finally:
        connection.close()


@pytest.mark.perf
def test_nfr_002_ingest_throughput(tmp_path: Path) -> None:
    rate, processed, elapsed, records = _ingest_rate(tmp_path, PERF_N)
    print(
        f"NFR-002 records_per_s={rate:.3f} processed={processed} records={records} "
        f"elapsed_s={elapsed:.3f} machine={_machine()}"
    )
    assert processed == PERF_N
    assert records == PERF_N
    assert rate >= NFR_002_MIN_RECORDS_PER_S


def test_nfr_002_ingest_throughput_ci_smoke(tmp_path: Path) -> None:
    rate, processed, elapsed, records = _ingest_rate(tmp_path, SMOKE_N)
    print(
        f"NFR-002-smoke records_per_s={rate:.3f} processed={processed} records={records} "
        f"elapsed_s={elapsed:.3f} n={SMOKE_N} machine={_machine()}"
    )
    assert processed == SMOKE_N
    assert records == SMOKE_N
    assert rate >= NFR_002_MIN_RECORDS_PER_S
