from __future__ import annotations

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.ids import new_id
from app.storage.models.base import Base, UpdatedAtMixin


class Workspace(UpdatedAtMixin, Base):
    __tablename__ = "workspaces"

    id: Mapped[str] = mapped_column(
        String(40),
        primary_key=True,
        default=lambda: new_id("ws"),
    )
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
