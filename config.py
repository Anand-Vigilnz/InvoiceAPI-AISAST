"""
File: config.py
Purpose: Load InvoiceAPI runtime settings from environment variables.
Author: Anand (anand@vigilnz.com)
Date: 2026-10-24
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_DATA_DIR = Path(__file__).resolve().parent / "data"


@dataclass(frozen=True)
class Settings:
    """Immutable runtime settings for InvoiceAPI."""

    data_dir: Path
    export_dir: Path


def load_settings() -> Settings:
    data_dir = Path(os.environ.get("INVOICEAPI_DATA_DIR", str(DEFAULT_DATA_DIR)))
    export_dir = Path(os.environ.get("INVOICEAPI_EXPORT_DIR", str(data_dir / "exports")))
    export_dir.mkdir(parents=True, exist_ok=True)
    return Settings(data_dir=data_dir, export_dir=export_dir)
