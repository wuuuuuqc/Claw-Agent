from __future__ import annotations

from sqlalchemy import select

from app.storage.models import ToolDefinition
from app.storage.repos.base import SqlAlchemyRepository


class ToolDefinitionRepository(SqlAlchemyRepository[ToolDefinition]):
    model = ToolDefinition

    def list_enabled(self) -> list[ToolDefinition]:
        statement = select(ToolDefinition).where(ToolDefinition.enabled.is_(True))
        return list(self.session.scalars(statement))
