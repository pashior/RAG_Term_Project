from __future__ import annotations

import sys
from pathlib import Path


def pytest_configure() -> None:
    """Make top-level project packages importable in tests.

    The codebase uses absolute imports like `from app.RagApp import RagApp`,
    assuming the repository's `rag_v2/` directory is on PYTHONPATH.
    """

    repo_dir = Path(__file__).resolve().parents[1]
    if str(repo_dir) not in sys.path:
        sys.path.insert(0, str(repo_dir))
