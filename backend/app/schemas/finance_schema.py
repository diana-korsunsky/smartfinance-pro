from __future__ import annotations

from decimal import Decimal

from marshmallow import fields, validate, validates_schema, ValidationError

from app.schemas.base import BaseSchema

TRANSACTION_TYPES = ("income", "expense", "transfer")
BUDGET_PERIODS = ("weekly", "monthly", "quarterly", "yearly")
GOAL_PRIORITIES = ("low", "medium", "high")
GOAL_STATUSES = ("active", "paused", "completed", "cancelled")


class PaginationSchema(BaseSchema):
    limit = fields.Integer(required=True)
    offset = fields.Integer(required=True)
    total = fields.Integer(required=True)


class AccountResponseSchema(BaseSchema):
    id = fields.String(required=True)
    user_id = fields.String(required=True)
    name = fields.String(required=True)
    account_type = fields.String(required=True)
    currency = fields.String(required=True)
    initial_balance = fields.Decimal(as_string=True, places=2)
    current_balance = fields.Decimal(as_string=True, places=2)
    is_active = fields.Boolean(required=True)
    created_at = fields.DateTime(format="iso")
    updated_at = fields.DateTime(format="iso")


class CategoryCreateSchema(BaseSchema):
    name = fields.String(required=True, validate=validate.Length(min=1, max=120))
    category_type = fields.String(required=True, validate=validate.OneOf(TRANSACTION_TYPES))
    parent_id = fields.String(load_default=None, allow_none=True)
    color = fields.String(load_default="#2b7a78", validate=validate.Length(min=4, max=20))
    icon = fields.String(load_default="circle", validate=validate.Length(min=1, max=60))


class CategoryUpdateSchema(BaseSchema):
    name = fields.String(validate=validate.Length(min=1, max=120))
    category_type = fields.String(validate=validate.OneOf(TRANSACTION_TYPES))
    parent_id = fields.String(allow_none=True)
    color = fields.String(validate=validate.Length(min=4, max=20))
    icon = fields.String(validate=validate.Length(min=1, max=60))
    is_active = fields.Boolean()


class CategoryResponseSchema(BaseSchema):
    id = fields.String(required=True)
    user_id = fields.String(required=True)
    parent_id = fields.String(allow_none=True)
    name = fields.String(required=True)
    category_type = fields.String(required=True)
    color = fields.String(required=True)
    icon = fields.String(required=True)
    is_system = fields.Boolean(required=True)
    is_active = fields.Boolean(required=True)
    created_at = fields.DateTime(format="iso")
    updated_at = fields.DateTime(format="iso")


class TransactionCreateSchema(BaseSchema):
    account_id = fields.String(required=True)
    category_id = fields.String(load_default=None, allow_none=True)
    transaction_type = fields.String(required=True, validate=validate.OneOf(TRANSACTION_TYPES))
    amount = fields.Decimal(required=True, as_string=True, places=2, validate=validate.Range(min=0.01))
    currency = fields.String(load_default="USD", validate=validate.Length(equal=3))
    occurred_at = fields.DateTime(required=False)
    description = fields.String(required=True, validate=validate.Length(min=1, max=255))
    merchant = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=120))
    notes = fields.String(load_default=None, allow_none=True)
    external_id = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=120))


class TransactionUpdateSchema(BaseSchema):
    account_id = fields.String()
    category_id = fields.String(allow_none=True)
    transaction_type = fields.String(validate=validate.OneOf(TRANSACTION_TYPES))
    amount = fields.Decimal(as_string=True, places=2, validate=validate.Range(min=0.01))
    currency = fields.String(validate=validate.Length(equal=3))
    occurred_at = fields.DateTime()
    description = fields.String(validate=validate.Length(min=1, max=255))
    merchant = fields.String(allow_none=True, validate=validate.Length(max=120))
    notes = fields.String(allow_none=True)
    external_id = fields.String(allow_none=True, validate=validate.Length(max=120))


class TransactionResponseSchema(BaseSchema):
    id = fields.String(required=True)
    user_id = fields.String(required=True)
    account_id = fields.String(required=True)
    category_id = fields.String(allow_none=True)
    transaction_type = fields.String(required=True)
    amount = fields.Decimal(as_string=True, places=2)
    currency = fields.String(required=True)
    occurred_at = fields.DateTime(format="iso")
    description = fields.String(required=True)
    merchant = fields.String(allow_none=True)
    notes = fields.String(allow_none=True)
    external_id = fields.String(allow_none=True)
    created_at = fields.DateTime(format="iso")
    updated_at = fields.DateTime(format="iso")


class BudgetCreateSchema(BaseSchema):
    category_id = fields.String(load_default=None, allow_none=True)
    name = fields.String(required=True, validate=validate.Length(min=1, max=120))
    amount = fields.Decimal(required=True, as_string=True, places=2, validate=validate.Range(min=0.01))
    currency = fields.String(load_default="USD", validate=validate.Length(equal=3))
    period = fields.String(load_default="monthly", validate=validate.OneOf(BUDGET_PERIODS))
    start_date = fields.Date(required=True)
    end_date = fields.Date(load_default=None, allow_none=True)

    @validates_schema
    def validate_dates(self, data: dict[str, object], **_: object) -> None:
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        if end_date and start_date and end_date < start_date:
            raise ValidationError("end_date must be on or after start_date.", field_name="end_date")


class BudgetUpdateSchema(BaseSchema):
    category_id = fields.String(allow_none=True)
    name = fields.String(validate=validate.Length(min=1, max=120))
    amount = fields.Decimal(as_string=True, places=2, validate=validate.Range(min=0.01))
    currency = fields.String(validate=validate.Length(equal=3))
    period = fields.String(validate=validate.OneOf(BUDGET_PERIODS))
    start_date = fields.Date()
    end_date = fields.Date(allow_none=True)
    is_active = fields.Boolean()

    @validates_schema
    def validate_dates(self, data: dict[str, object], **_: object) -> None:
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        if end_date and start_date and end_date < start_date:
            raise ValidationError("end_date must be on or after start_date.", field_name="end_date")


class BudgetResponseSchema(BaseSchema):
    id = fields.String(required=True)
    user_id = fields.String(required=True)
    category_id = fields.String(allow_none=True)
    name = fields.String(required=True)
    amount = fields.Decimal(as_string=True, places=2)
    currency = fields.String(required=True)
    period = fields.String(required=True)
    start_date = fields.Date()
    end_date = fields.Date(allow_none=True)
    is_active = fields.Boolean(required=True)
    created_at = fields.DateTime(format="iso")
    updated_at = fields.DateTime(format="iso")


class GoalCreateSchema(BaseSchema):
    name = fields.String(required=True, validate=validate.Length(min=1, max=120))
    target_amount = fields.Decimal(required=True, as_string=True, places=2, validate=validate.Range(min=0.01))
    current_amount = fields.Decimal(
        load_default=Decimal("0.00"),
        as_string=True,
        places=2,
        validate=validate.Range(min=0),
    )
    currency = fields.String(load_default="USD", validate=validate.Length(equal=3))
    target_date = fields.Date(load_default=None, allow_none=True)
    priority = fields.String(load_default="medium", validate=validate.OneOf(GOAL_PRIORITIES))
    status = fields.String(load_default="active", validate=validate.OneOf(GOAL_STATUSES))
    description = fields.String(load_default=None, allow_none=True)


class GoalUpdateSchema(BaseSchema):
    name = fields.String(validate=validate.Length(min=1, max=120))
    target_amount = fields.Decimal(as_string=True, places=2, validate=validate.Range(min=0.01))
    current_amount = fields.Decimal(as_string=True, places=2, validate=validate.Range(min=0))
    currency = fields.String(validate=validate.Length(equal=3))
    target_date = fields.Date(allow_none=True)
    priority = fields.String(validate=validate.OneOf(GOAL_PRIORITIES))
    status = fields.String(validate=validate.OneOf(GOAL_STATUSES))
    description = fields.String(allow_none=True)


class GoalResponseSchema(BaseSchema):
    id = fields.String(required=True)
    user_id = fields.String(required=True)
    name = fields.String(required=True)
    target_amount = fields.Decimal(as_string=True, places=2)
    current_amount = fields.Decimal(as_string=True, places=2)
    currency = fields.String(required=True)
    target_date = fields.Date(allow_none=True)
    priority = fields.String(required=True)
    status = fields.String(required=True)
    description = fields.String(allow_none=True)
    created_at = fields.DateTime(format="iso")
    updated_at = fields.DateTime(format="iso")
