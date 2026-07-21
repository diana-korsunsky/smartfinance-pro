from __future__ import annotations

from flask import jsonify, request

from app.controllers.request_utils import query_date, query_int
from app.middleware.auth import get_authenticated_user
from app.schemas import (
    TransactionCreateSchema,
    TransactionResponseSchema,
    TransactionUpdateSchema,
    load_validated,
)
from app.services import TransactionService

transaction_response_schema = TransactionResponseSchema()
transactions_response_schema = TransactionResponseSchema(many=True)


def create_transaction() -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(TransactionCreateSchema(), request.get_json(silent=True))
    transaction = TransactionService().create_transaction(actor, payload)
    return jsonify({"transaction": transaction_response_schema.dump(transaction)}), 201


def list_transactions() -> tuple[object, int]:
    actor = get_authenticated_user()
    limit = query_int("limit", 50)
    offset = query_int("offset", 0)
    filters = {
        "account_id": request.args.get("account_id"),
        "category_id": request.args.get("category_id"),
        "transaction_type": request.args.get("type"),
        "start_date": query_date("start_date"),
        "end_date": query_date("end_date"),
        "search": request.args.get("search"),
    }
    transactions, total = TransactionService().list_transactions(
        actor,
        limit=limit,
        offset=offset,
        filters=filters,
    )
    return (
        jsonify(
            {
                "transactions": transactions_response_schema.dump(transactions),
                "pagination": {
                    "limit": min(max(limit, 1), 100),
                    "offset": max(offset, 0),
                    "total": total,
                },
            }
        ),
        200,
    )


def get_transaction(transaction_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    transaction = TransactionService().get_transaction(actor, transaction_id)
    return jsonify({"transaction": transaction_response_schema.dump(transaction)}), 200


def update_transaction(transaction_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    payload = load_validated(TransactionUpdateSchema(), request.get_json(silent=True))
    transaction = TransactionService().update_transaction(actor, transaction_id, payload)
    return jsonify({"transaction": transaction_response_schema.dump(transaction)}), 200


def delete_transaction(transaction_id: str) -> tuple[object, int]:
    actor = get_authenticated_user()
    TransactionService().delete_transaction(actor, transaction_id)
    return jsonify({"message": "Transaction deleted."}), 200
