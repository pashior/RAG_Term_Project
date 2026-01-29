from __future__ import annotations

from pathlib import Path

import pytest

from model.ConfigLoader import ConfigLoader


def test_config_loader_reads_yaml(tmp_path: Path) -> None:
    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text(
        """
docPaths:
  - docs/1.txt
artifactDir: artifacts
chunkSize: 100
chunkOverlap: 10
params:
  keywordTopN: 5
""".strip(),
        encoding="utf-8",
    )

    cfg = ConfigLoader().load_config(str(cfg_file))
    assert cfg.docPaths == ["docs/1.txt"]
    assert cfg.chunkSize == 100
    assert cfg.params["keywordTopN"] == 5


def test_config_loader_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError):
        ConfigLoader().load_config(str(tmp_path / "nope.yaml"))
