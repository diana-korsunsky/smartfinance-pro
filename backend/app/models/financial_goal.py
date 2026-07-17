from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import CheckConstraint, Date, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import db
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class FinancialGoal(UUIDPrimaryKeyMixin, TimestampMixin, db.Model):
    """Longer-term financial target tracked by the user."""

    __tablename__ = "financial_goals"
    __table_args__ = (
        CheckConstraint("target_amount > 0", name="financial_goal_target_amount_positive"),
        CheckConstraint("current_amount >= 0", name="financial_goal_current_amount_non_negative"),
        CheckConstraint("priority in ('low', 'medium', 'high')", name="financial_goal_priority_valid"),
        CheckConstraint("status in ('active', 'paused', 'completed', 'cancelled')", name="financial_goal_status_valid"),
    )

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    target_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    current_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    priority: Mapped[str] = mapped_column(String(30), nullable=False, default="medium")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="active")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="financial_goals")

    def __repr__(self) -> str:
        return f"<FinancialGoal name={self.name!r} status={self.status!r}>"
