from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.ids import new_id
from app.storage.models.base import Base, UpdatedAtMixin


class ToolDefinition(UpdatedAtMixin, Base):
    __tablename__ = "tool_definitions"

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("tool"),
    )
    name: Mapped[str] = mapped_column(String(255))
    tool_kind: Mapped[str] = mapped_column(String(80))
    transport: Mapped[str] = mapped_column(String(80))
    command_or_url: Mapped[str] = mapped_column(Text())
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    risk_tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    timeout_seconds: Mapped[int] = mapped_column(Integer, default=30)
    connection_config: Mapped[dict[str, object]] = mapped_column(JSON, default=dict)
    secret_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    capability_tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    last_health_status: Mapped[str | None] = mapped_column(String(80), nullable=True)
    last_checked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
