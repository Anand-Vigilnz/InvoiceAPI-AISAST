"""
File: auth.py
Purpose: Bearer-token authentication (require_user) and the admin role check (require_admin).
Author: Anand (anand@vigilnz.com)
Date: 2026-10-24
"""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass

from fastapi import Depends, Header, HTTPException, Request

from db import Database

BEARER_PREFIX = "Bearer "
ROLE_ADMIN = "admin"
HTTP_UNAUTHORIZED = 401
HTTP_FORBIDDEN = 403

logger = logging.getLogger("invoiceapi.auth")


@dataclass(frozen=True)
class User:
    """The authenticated caller."""

    id: str
    org_id: str
    role: str


def token_digest(token: str) -> str:
    """SHA-256 of a high-entropy API token; only digests are stored."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_db(request: Request) -> Database:
    return request.app.state.db


def require_user(request: Request, authorization: str = Header(default="")) -> User:
    """Resolve the bearer token to a user, or reject with 401."""
    if not authorization.startswith(BEARER_PREFIX):
        logger.warning("operation=auth outcome=denied reason=no_bearer")
        raise HTTPException(status_code=HTTP_UNAUTHORIZED, detail="Unauthorized")
    digest = token_digest(authorization[len(BEARER_PREFIX):])
    rows = get_db(request).run_query("SELECT id, org_id, role FROM users WHERE token_sha256 = ?", (digest,))
    if not rows:
        logger.warning("operation=auth outcome=denied reason=unknown_token")
        raise HTTPException(status_code=HTTP_UNAUTHORIZED, detail="Unauthorized")
    return User(**rows[0])


def require_admin(user: User = Depends(require_user)) -> User:
    """Allow only admins of the caller's own org."""
    if user.role != ROLE_ADMIN:
        logger.warning("operation=authz outcome=denied user=%s", user.id)
        raise HTTPException(status_code=HTTP_FORBIDDEN, detail="Forbidden")
    return user
