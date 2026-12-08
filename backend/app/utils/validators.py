"""File, filename, and dataset validation helpers."""

import re
from pathlib import Path
from fastapi import HTTPException, status

SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def sanitize_csv_filename(filename: str | None) -> str:
    """Validate and sanitize an uploaded CSV filename to prevent path traversal."""
    if not filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is missing.",
        )

    base = Path(filename).name
    if not base.lower().endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only .csv files are supported.",
        )

    cleaned = SAFE_FILENAME_RE.sub("_", base).strip("._")
    if not cleaned or not cleaned.lower().endswith(".csv"):
        cleaned = f"dataset_{cleaned or 'upload'}.csv"
    return cleaned


def resolve_non_overwriting_path(directory: Path, filename: str) -> Path:
    """Return a unique path inside directory without overwriting existing files."""
    candidate = directory / filename
    if not candidate.exists():
        return candidate

    stem = candidate.stem
    suffix = candidate.suffix
    counter = 1
    while True:
        alt = directory / f"{stem}_{counter}{suffix}"
        if not alt.exists():
            return alt
        counter += 1


def validate_file_size(size_bytes: int, max_bytes: int) -> None:
    if size_bytes <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded CSV file is empty.",
        )
    if size_bytes > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {max_mb} MB.",
        )
