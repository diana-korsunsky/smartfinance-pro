from __future__ import annotations

from flask import jsonify

from app.controllers.request_utils import query_bool, query_int
from app.middleware.auth import get_authenticated_user
from app.schemas import AccountResponseSchema
from app.services import AccountService

account_response_schema = AccountResponseSchema(many=True)


def list_accounts() -> tuple[object, int]:
    actor = get_authenticated_user()
    limit = min(max(query_int("limit", 50), 1), 100)
    offset = max(query_int("offset", 0), 0)
    accounts, total = AccountService().list_accounts(
        actor,
        limit=limit,
        offset=offset,
        include_inactive=query_bool("include_inactive", False),
    )
    return (
        jsonify(
            {
                "accounts": account_response_schema.dump(accounts),
                "pagination": {"limit": limit, "offset": offset, "total": total},
            }
        ),
        200,
    )
