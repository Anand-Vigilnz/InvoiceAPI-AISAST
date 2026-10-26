"""
File: invoices.py
Purpose: Invoice routes: list, search, read, create and delete invoices of the caller's org.
Author: Anand (anand@vigilnz.com)
Date: 2026-10-24
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field

from auth import User, get_db, require_admin, require_user
from db import Row

MAX_SEARCH_CHARS = 100
MAX_AMOUNT_CENTS = 100_000_000
EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
LIKE_ESCAPE = "\\"
HTTP_NOT_FOUND = 404

logger = logging.getLogger("invoiceapi.invoices")

router = APIRouter(prefix="/invoices", tags=["invoices"])


class InvoiceIn(BaseModel):
    customer_email: str = Field(pattern=EMAIL_PATTERN, max_length=254)
    amount_cents: int = Field(gt=0, le=MAX_AMOUNT_CENTS)


def _like_pattern(text: str) -> str:
    """Build a LIKE pattern that matches text literally (escapes %, _ and the escape char)."""
    escaped = (
        text.replace(LIKE_ESCAPE, LIKE_ESCAPE * 2)
        .replace("%", LIKE_ESCAPE + "%")
        .replace("_", LIKE_ESCAPE + "_")
    )
    return "%" + escaped + "%"


@router.get("")
def list_invoices(request: Request, user: User = Depends(require_user)) -> list[Row]:
    return get_db(request).run_query(
        "SELECT id, customer_email, amount_cents FROM invoices WHERE org_id = ? ORDER BY id", (user.org_id,)
    )


@router.get("/search")
def search_invoices(
    request: Request,
    q: str = Query(min_length=1, max_length=MAX_SEARCH_CHARS),
    user: User = Depends(require_user),
) -> list[Row]:
    sql = (
        "SELECT id, customer_email, amount_cents FROM invoices "
        "WHERE org_id = ? AND customer_email LIKE ? ESCAPE '\\' ORDER BY id"
    )
    return get_db(request).run_query(sql, (user.org_id, _like_pattern(q)))


@router.get("/{invoice_id}")
def get_invoice(invoice_id: int, request: Request, user: User = Depends(require_user)) -> Row:
    rows = get_db(request).run_query(
        "SELECT id, org_id, customer_email, amount_cents FROM invoices WHERE id = ?", (invoice_id,)
    )
    if not rows:
        raise HTTPException(status_code=HTTP_NOT_FOUND, detail="Not found")
    logger.info("operation=get_invoice user=%s outcome=ok", user.id)
    return rows[0]


@router.post("", status_code=201)
def create_invoice(body: InvoiceIn, request: Request, user: User = Depends(require_user)) -> dict[str, int]:
    rows = get_db(request).run_query(
        "INSERT INTO invoices (org_id, customer_email, amount_cents) VALUES (?, ?, ?) RETURNING id",
        (user.org_id, body.customer_email, body.amount_cents),
    )
    return {"id": rows[0]["id"]}


@router.delete("/{invoice_id}", status_code=204, dependencies=[Depends(require_admin)])
def delete_invoice(invoice_id: int, request: Request, user: User = Depends(require_user)) -> Response:
    rows = get_db(request).run_query(
        "DELETE FROM invoices WHERE id = ? AND org_id = ? RETURNING id", (invoice_id, user.org_id)
    )
    if not rows:
        raise HTTPException(status_code=HTTP_NOT_FOUND, detail="Not found")
    return Response(status_code=204)
