"""Shared test fixtures for Gerhard test suite.

Gerhard is published as a **code-only** release: the generated data trees
(``Output/``, ``Countries/``, ``Technical/data/``) are not part of the
repository. Tests that assert against those trees therefore SKIP on a fresh
clone instead of failing. Populate ``DATA_ROOT`` and run the pipeline
(see ``data/MANIFEST.md``) and the same tests will run for real.
"""
import pytest
from pathlib import Path

GENERATED_DATA_HINT = (
    "not present in this code-only release; run the pipeline against your own "
    "DATA_ROOT to generate it (see data/MANIFEST.md)"
)


def require_generated(path: Path, label: str) -> Path:
    """Return ``path``, or skip the test if it has not been generated yet.

    An empty directory counts as "not generated": several pipeline modules
    create their output directories as an import side effect, so mere existence
    is not evidence that anything was produced.
    """
    missing = not path.exists()
    if not missing and path.is_dir():
        missing = not any(p.is_file() for p in path.rglob("*"))
    if missing:
        pytest.skip(f"{label} {GENERATED_DATA_HINT}")
    return path


@pytest.fixture
def project_root():
    """Return the Gerhard project root directory."""
    return Path(__file__).resolve().parent.parent.parent


@pytest.fixture
def output_data_dir(project_root):
    """Return the Output/Data directory (skips if not generated)."""
    return require_generated(project_root / "Output" / "Data", "Output/Data/")


@pytest.fixture
def output_pdfs_dir(project_root):
    """Return the Output/PDFs directory (skips if not generated)."""
    return require_generated(project_root / "Output" / "PDFs", "Output/PDFs/")


@pytest.fixture
def countries_dir(project_root):
    """Return the Countries directory (skips if not generated)."""
    return require_generated(project_root / "Countries", "Countries/")


@pytest.fixture
def src_dir(project_root):
    """Return the Technical/src directory."""
    return project_root / "Technical" / "src"


@pytest.fixture
def raw_data_dir(project_root):
    """Return the Technical/data/raw directory (skips if not present)."""
    return require_generated(
        project_root / "Technical" / "data" / "raw", "Technical/data/raw/"
    )
