"""
File: tests/conftest.py
Purpose: Shared fixtures: an InvoiceAPI test client over a fresh seeded database in a temp dir.
Author: Anand (anand@vigilnz.com)
Date: 2026-10-24
"""

from __future__ import annotations

import shutil
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from db import SEED_FILE_NAME

PROJECT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ALICE = {"Authorization": "Bearer demo-token-alice"}
BOB_ADMIN = {"Authorization": "Bearer demo-token-bob"}
CAROL = {"Authorization": "Bearer demo-token-carol"}


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    shutil.copy(PROJECT_DATA_DIR / SEED_FILE_NAME, tmp_path / SEED_FILE_NAME)
    monkeypatch.setenv("INVOICEAPI_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("INVOICEAPI_EXPORT_DIR", str(tmp_path / "exports"))
    from main import app

    with TestClient(app) as test_client:
        yield test_client
