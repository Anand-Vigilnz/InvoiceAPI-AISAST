"""
File: main.py
Purpose: InvoiceAPI HTTP app (FastAPI): wires settings, the database and the routers; GET /health.
Author: Anand (anand@vigilnz.com)
Date: 2026-10-24
"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

import exports
import invoices
from config import load_settings
from db import Database

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"

logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
logger = logging.getLogger("invoiceapi")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = load_settings()
    database = Database(settings.data_dir)
    database.initialize()
    app.state.settings = settings
    app.state.db = database
    logger.info("operation=startup outcome=ok")
    yield


app = FastAPI(title="InvoiceAPI", lifespan=lifespan)
app.include_router(invoices.router)
app.include_router(exports.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
