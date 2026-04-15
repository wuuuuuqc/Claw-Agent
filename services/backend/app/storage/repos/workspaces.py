from __future__ import annotations

from app.storage.models import Workspace
from app.storage.repos.base import SqlAlchemyRepository


class WorkspaceRepository(SqlAlchemyRepository[Workspace]):
    model = Workspace
