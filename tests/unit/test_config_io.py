# SPDX-License-Identifier: Apache-2.0
from pathlib import Path

from typer.testing import CliRunner

from lodestone.cli import app

runner = CliRunner()


def test_source_add_preserves_comments_and_tables(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    assert runner.invoke(app, ["init", str(workspace)]).exit_code == 0
    config_path = workspace / "lodestone.toml"
    original = config_path.read_text(encoding="utf-8")
    config_path.write_text(
        original.replace(
            "schema_version = 1",
            "# keep this comment\nschema_version = 1",
        )
        + '\n# extra table comment\n[llm]\nmodel = "local"\n',
        encoding="utf-8",
    )
    docs = tmp_path / "docs"
    docs.mkdir()
    result = runner.invoke(
        app,
        [
            "source",
            "add",
            "wiki",
            "--kind",
            "files",
            "--path",
            str(docs),
            "--config",
            str(config_path),
        ],
    )
    assert result.exit_code == 0, result.output
    text = config_path.read_text(encoding="utf-8")
    assert "# keep this comment" in text
    assert "# extra table comment" in text
    assert "[llm]" in text
    assert "local" in text
    assert 'name = "wiki"' in text or 'name="wiki"' in text
