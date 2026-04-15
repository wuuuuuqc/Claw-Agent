from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.ids import new_id
from app.storage.models.base import Base, CreatedAtMixin


class ApprovalRequest(CreatedAtMixin, Base):
    __tablename__ = "approval_requests"

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("approval"),
    )
    task_id: Mapped[str] = mapped_column(
        String(40),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        index=True,
    )
    action_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    approval_kind: Mapped[str] = mapped_column(String(80))
    target_type: Mapped[str] = mapped_column(String(80))
    target_id: Mapped[str] = mapped_column(String(80))
    reason: Mapped[str | None] = mapped_column(Text(), nullable=True)
    status: Mapped[str] = mapped_column(String(80), default="pending")
    risk_level: Mapped[str] = mapped_column(String(40), default="medium")
    snapshot_payload: Mapped[dict[str, object]] = mapped_column(JSON, default=dict)
    resolved_by: Mapped[str | None] = mapped_column(String(80), nullable=True)
    resolution_note: Mapped[str | None] = mapped_column(Text(), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
