"""
File: tests/test_api.py
Purpose: Functional tests for the InvoiceAPI routes (auth, list, search, read, create, delete, export).
Author: Anand (anand@vigilnz.com)
Date: 2026-10-24
"""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from conftest import ALICE, BOB_ADMIN, CAROL


def test_health_is_public(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_missing_or_unknown_token_is_401(client: TestClient) -> None:
    assert client.get("/invoices").status_code == 401
    assert client.get("/invoices", headers={"Authorization": "Bearer nope"}).status_code == 401


def test_list_returns_only_own_org(client: TestClient) -> None:
    emails = [row["customer_email"] for row in client.get("/invoices", headers=CAROL).json()]
    assert emails == ["finance@globex.test"]


def test_search_matches_literally(client: TestClient) -> None:
    assert [r["customer_email"] for r in client.get("/invoices/search", params={"q": "billing"}, headers=ALICE).json()] == [
        "billing@acme.test"
    ]
    assert client.get("/invoices/search", params={"q": "%"}, headers=ALICE).json() == []


def test_read_own_invoice(client: TestClient) -> None:
    body = client.get("/invoices/1", headers=ALICE).json()
    assert body["customer_email"] == "ap@acme.test"
    assert client.get("/invoices/999", headers=ALICE).status_code == 404


def test_create_then_list(client: TestClient) -> None:
    created = client.post("/invoices", json={"customer_email": "new@acme.test", "amount_cents": 500}, headers=ALICE)
    assert created.status_code == 201
    assert any(r["id"] == created.json()["id"] for r in client.get("/invoices", headers=ALICE).json())
    bad = client.post("/invoices", json={"customer_email": "x", "amount_cents": -1}, headers=ALICE)
    assert bad.status_code == 422


def test_delete_needs_admin(client: TestClient) -> None:
    assert client.delete("/invoices/2", headers=ALICE).status_code == 403
    assert client.delete("/invoices/2", headers=BOB_ADMIN).status_code == 204
    assert client.delete("/invoices/3", headers=BOB_ADMIN).status_code == 404


def test_export_writes_csv(client: TestClient, tmp_path: Path) -> None:
    response = client.post("/exports", json={"org_id": "o-1"})
    assert response.status_code == 201
    lines = (tmp_path / "exports" / f"{response.json()['export_id']}.csv").read_text(encoding="utf-8").splitlines()
    assert lines[0] == "id,customer_email,amount_cents" and len(lines) == 3
