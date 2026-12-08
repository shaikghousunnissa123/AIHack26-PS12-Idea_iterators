
"""Dataset upload, validation, caching, and metadata management service."""

import json
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import HTTPException, UploadFile, status

from backend.app.config import settings
from backend.app.core.database import get_db_connection, init_db
from backend.app.core.logging import logger
from backend.app.utils.preprocessing import load_and_validate_dataframe
from backend.app.utils.validators import (
    resolve_non_overwriting_path,
    sanitize_csv_filename,
    validate_file_size,
)

# In-memory cache: filename -> (mtime, DataFrame, diagnostics)
_DF_CACHE: dict[str, tuple[float, pd.DataFrame, dict[str, Any]]] = {}


def _save_dataset_record(
    filename: str,
    stored_path: Path,
    processed_path: Path,
    diagnostics: dict[str, Any],
    set_active: bool = True,
) -> dict[str, Any]:
    init_db()

    with get_db_connection() as conn:
        if set_active:
            conn.execute("UPDATE uploaded_datasets SET is_active = 0")

        conn.execute(
            """
            INSERT INTO uploaded_datasets (
                filename, stored_path, processed_path, row_count,
                interval_minutes, columns_json, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(filename) DO UPDATE SET
                stored_path = excluded.stored_path,
                processed_path = excluded.processed_path,
                row_count = excluded.row_count,
                interval_minutes = excluded.interval_minutes,
                columns_json = excluded.columns_json,
                is_active = excluded.is_active
            """,
            (
                filename,
                str(stored_path),
                str(processed_path),
                diagnostics["row_count_valid"],
                diagnostics["interval_minutes"],
                json.dumps(diagnostics["columns"]),
                1 if set_active else 0,
            ),
        )

        row = conn.execute(
            "SELECT * FROM uploaded_datasets WHERE filename = ?",
            (filename,),
        ).fetchone()

        return dict(row)


async def upload_csv_dataset(file: UploadFile) -> dict[str, Any]:
    """Validate, store raw CSV, process clean copy, and register dataset."""

    safe_name = sanitize_csv_filename(file.filename)
    content = await file.read()

    validate_file_size(len(content), settings.MAX_UPLOAD_SIZE_BYTES)

    raw_path = resolve_non_overwriting_path(
        settings.RAW_DATA_DIR,
        safe_name,
    )

    raw_path.write_bytes(content)

    try:
        clean_df, diagnostics = load_and_validate_dataframe(raw_path)

    except ValueError as exc:
        raw_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    processed_path = (
        settings.PROCESSED_DATA_DIR / f"processed_{raw_path.name}"
    )

    clean_df.to_csv(processed_path, index=False)

    _DF_CACHE[raw_path.name] = (
        processed_path.stat().st_mtime,
        clean_df,
        diagnostics,
    )

    record = _save_dataset_record(
        filename=raw_path.name,
        stored_path=raw_path,
        processed_path=processed_path,
        diagnostics=diagnostics,
        set_active=True,
    )

    logger.info(
        "Uploaded and activated dataset '%s' (%d valid rows)",
        raw_path.name,
        diagnostics["row_count_valid"],
    )

    return {
        "status": "success",
        "message": f"Dataset '{raw_path.name}' uploaded and set as active.",
        "dataset": {
            "filename": record["filename"],
            "stored_path": record["stored_path"],
            "processed_path": record["processed_path"],
            "row_count": record["row_count"],
            "interval_minutes": record["interval_minutes"],
            "is_active": bool(record["is_active"]),
            "uploaded_at": record["uploaded_at"],
        },
        "diagnostics": diagnostics,
    }


def list_datasets() -> list[dict[str, Any]]:
    init_db()

    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM uploaded_datasets
            ORDER BY is_active DESC, id DESC
            """
        ).fetchall()

    result = []

    for row in rows:
        item = dict(row)
        item["is_active"] = bool(item["is_active"])
        item["columns"] = json.loads(
            item.pop("columns_json", "[]")
        )
        result.append(item)

    return result


def select_active_dataset(filename: str) -> dict[str, Any]:
    init_db()

    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT * FROM uploaded_datasets WHERE filename = ?",
            (filename,),
        ).fetchone()

        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dataset '{filename}' not found.",
            )

        conn.execute(
            "UPDATE uploaded_datasets SET is_active = 0"
        )

        conn.execute(
            "UPDATE uploaded_datasets SET is_active = 1 WHERE filename = ?",
            (filename,),
        )

        updated = conn.execute(
            "SELECT * FROM uploaded_datasets WHERE filename = ?",
            (filename,),
        ).fetchone()

    item = dict(updated)
    item["is_active"] = bool(item["is_active"])
    item["columns"] = json.loads(
        item.pop("columns_json", "[]")
    )

    return item


def get_active_dataset_record() -> dict[str, Any]:
    init_db()

    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT * FROM uploaded_datasets
            WHERE is_active = 1
            LIMIT 1
            """
        ).fetchone()

        if not row:
            row = conn.execute(
                """
                SELECT * FROM uploaded_datasets
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()

            if row:
                conn.execute(
                    """
                    UPDATE uploaded_datasets
                    SET is_active = 1
                    WHERE id = ?
                    """,
                    (row["id"],),
                )

    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                "No active dataset found. Please upload a CSV "
                "dataset first via POST /api/data/upload."
            ),
        )

    item = dict(row)
    item["is_active"] = bool(item["is_active"])
    item["columns"] = json.loads(
        item.pop("columns_json", "[]")
    )

    return item


def load_active_dataframe() -> tuple[
    pd.DataFrame,
    dict[str, Any],
    dict[str, Any],
]:
    """Return active DataFrame, diagnostics, and dataset record."""

    record = get_active_dataset_record()

    filename = record["filename"]

    target_path = Path(
        record["processed_path"] or record["stored_path"]
    )

    if not target_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset file '{target_path}' is missing on disk.",
        )

    mtime = target_path.stat().st_mtime

    cached = _DF_CACHE.get(filename)

    if cached and cached[0] == mtime:
        return cached[1], cached[2], record

    clean_df, diagnostics = load_and_validate_dataframe(
        target_path
    )

    _DF_CACHE[filename] = (
        mtime,
        clean_df,
        diagnostics,
    )

    return clean_df, diagnostics, record


def get_dataset_preview(
    filename: str | None = None,
    limit: int = 15,
) -> dict[str, Any]:

    limit = max(1, min(limit, 50))

    if filename:
        init_db()

        with get_db_connection() as conn:
            row = conn.execute(
                """
                SELECT * FROM uploaded_datasets
                WHERE filename = ?
                """,
                (filename,),
            ).fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail=f"Dataset '{filename}' not found.",
            )

        path = Path(
            row["processed_path"] or row["stored_path"]
        )

        df, _ = load_and_validate_dataframe(path)

        target_name = filename

    else:
        df, _, record = load_active_dataframe()
        target_name = record["filename"]

    preview_df = df.head(limit).copy()

    preview_df["date"] = preview_df["date"].dt.strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    rows = preview_df.fillna("").to_dict(
        orient="records"
    )

    return {
        "filename": target_name,
        "rows": rows,
        "total_rows": int(len(df)),
        "preview_count": len(rows),
    }


def get_dataset_stats(
    filename: str | None = None,
) -> dict[str, Any]:

    if filename:
        init_db()

        with get_db_connection() as conn:
            row = conn.execute(
                """
                SELECT * FROM uploaded_datasets
                WHERE filename = ?
                """,
                (filename,),
            ).fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail=f"Dataset '{filename}' not found.",
            )

        path = Path(
            row["processed_path"] or row["stored_path"]
        )

        df, diagnostics = load_and_validate_dataframe(path)

        target_name = filename

    else:
        df, diagnostics, record = load_active_dataframe()
        target_name = record["filename"]

    usage = df["Usage_kWh"]

    return {
        "filename": target_name,
        "diagnostics": diagnostics,
        "usage_kwh_summary": {
            "count": int(usage.count()),
            "total": round(float(usage.sum()), 3),
            "mean": round(float(usage.mean()), 3),
            "std": (
                round(float(usage.std()), 3)
                if len(usage) > 1
                else 0.0
            ),
            "min": round(float(usage.min()), 3),
            "max": round(float(usage.max()), 3),
        },
    }
