"""
File: exports.py
Purpose: Export one org's invoices as a CSV file in the export directory.
Author: Anand (anand@vigilnz.com)
Date: 2026-10-24
"""

from __future__ import annotations

import csv
import logging
import uuid

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from auth import get_db

ORG_ID_PATTERN = r"^o-[0-9]{1,6}$"
EXPORT_FIELDS = ("id", "customer_email", "amount_cents")

logger = logging.getLogger("invoiceapi.exports")

router = APIRouter(prefix="/exports", tags=["exports"])


class ExportIn(BaseModel):
    org_id: str = Field(pattern=ORG_ID_PATTERN)


@router.post("", status_code=201)
def create_export(body: ExportIn, request: Request) -> dict[str, str]:
    rows = get_db(request).run_query(
        "SELECT id, customer_email, amount_cents FROM invoices WHERE org_id = ? ORDER BY id", (body.org_id,)
    )
    export_id = uuid.uuid4().hex
    path = request.app.state.settings.export_dir / f"{export_id}.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=EXPORT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    logger.info("operation=create_export org=%s rows=%d outcome=ok", body.org_id, len(rows))
    return {"export_id": export_id}
