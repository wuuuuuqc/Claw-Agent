from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.ids import new_id
from app.storage.models.base import Base, UpdatedAtMixin


class RepoSource(UpdatedAtMixin, Base):
    __tablename__ = "repo_sources"
    __table_args__ = (
        UniqueConstraint(
            "workspace_id",
            "canonical_git_url",
            name="uq_repo_sources_workspace_canonical_url",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("repo"),
    )
    workspace_id: Mapped[str] = mapped_column(
        String(40),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        index=True,
    )
    canonical_git_url: Mapped[str] = mapped_column(Text())
    display_git_url: Mapped[str] = mapped_column(Text())
    default_branch: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_snapshot_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    last_snapshot_commit: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    last_snapshot_status: Mapped[str | None] = mapped_column(
        String(80),
        nullable=True,
    )
