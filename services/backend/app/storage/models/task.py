from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.ids import new_id
from app.storage.models.base import Base, CreatedAtMixin, UpdatedAtMixin


class Task(UpdatedAtMixin, Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("task"),
    )
    workspace_id: Mapped[str] = mapped_column(
        String(40),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        index=True,
    )
    task_type: Mapped[str] = mapped_column(String(80))
    goal: Mapped[str] = mapped_column(Text())
    status: Mapped[str] = mapped_column(String(80), index=True)
    plan_id: Mapped[str | None] = mapped_column(String(40), nullable=True)
    result_id: Mapped[str | None] = mapped_column(String(40), nullable=True)
    input_payload: Mapped[dict[str, object]] = mapped_column(JSON, default=dict)
    repo_source_id: Mapped[str | None] = mapped_column(
        String(40),
        ForeignKey("repo_sources.id", ondelete="SET NULL"),
        nullable=True,
    )
    blocking_approval_id: Mapped[str | None] = mapped_column(String(40), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    failed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


class TaskPlan(CreatedAtMixin, Base):
    __tablename__ = "task_plans"
    __table_args__ = (
        UniqueConstraint("task_id", "version", name="uq_task_plans_task_version"),
    )

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("plan"),
    )
    task_id: Mapped[str] = mapped_column(
        String(40),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(80))
    summary: Mapped[str] = mapped_column(Text())
    steps: Mapped[list[str]] = mapped_column(JSON, default=list)
    required_tools: Mapped[list[str]] = mapped_column(JSON, default=list)
    approval_points: Mapped[list[str]] = mapped_column(JSON, default=list)
    confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


class TaskEvent(CreatedAtMixin, Base):
    __tablename__ = "task_events"
    __table_args__ = (
        UniqueConstraint("task_id", "sequence_no", name="uq_task_events_task_sequence"),
    )

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("event"),
    )
    task_id: Mapped[str] = mapped_column(
        String(40),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        index=True,
    )
    sequence_no: Mapped[int] = mapped_column(Integer)
    event_type: Mapped[str] = mapped_column(String(80))
    phase: Mapped[str | None] = mapped_column(String(80), nullable=True)
    summary: Mapped[str | None] = mapped_column(Text(), nullable=True)
    correlation_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    payload: Mapped[dict[str, object]] = mapped_column(JSON, default=dict)


class TaskResult(CreatedAtMixin, Base):
    __tablename__ = "task_results"

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("result"),
    )
    task_id: Mapped[str] = mapped_column(
        String(40),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )
    summary: Mapped[str] = mapped_column(Text())
    result_payload: Mapped[dict[str, object]] = mapped_column(JSON, default=dict)
    rendered_markdown: Mapped[str] = mapped_column(Text())
