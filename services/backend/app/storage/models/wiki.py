from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.ids import new_id
from app.storage.models.base import Base, CreatedAtMixin, UpdatedAtMixin


class WikiPage(UpdatedAtMixin, Base):
    __tablename__ = "wiki_pages"

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("wiki"),
    )
    workspace_id: Mapped[str] = mapped_column(
        String(40),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text())
    source_task_id: Mapped[str | None] = mapped_column(String(40), nullable=True)


class WikiRevision(CreatedAtMixin, Base):
    __tablename__ = "wiki_revisions"

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("revision"),
    )
    page_id: Mapped[str] = mapped_column(
        String(40),
        ForeignKey("wiki_pages.id", ondelete="CASCADE"),
        index=True,
    )
    content: Mapped[str] = mapped_column(Text())
    source_task_id: Mapped[str | None] = mapped_column(String(40), nullable=True)
    editor_kind: Mapped[str] = mapped_column(String(80))


class WikiProposal(CreatedAtMixin, Base):
    __tablename__ = "wiki_proposals"

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("proposal"),
    )
    task_id: Mapped[str] = mapped_column(
        String(40),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        index=True,
    )
    target_page_id: Mapped[str | None] = mapped_column(
        String(40),
        ForeignKey("wiki_pages.id", ondelete="SET NULL"),
        nullable=True,
    )
    proposed_title: Mapped[str] = mapped_column(String(255))
    proposed_content: Mapped[str] = mapped_column(Text())
    change_kind: Mapped[str] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(80), default="pending")
    preview_summary: Mapped[str] = mapped_column(Text())
    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
