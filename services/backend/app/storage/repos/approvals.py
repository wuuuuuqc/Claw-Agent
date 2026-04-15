from __future__ import annotations

from sqlalchemy import select

from app.storage.models import ApprovalRequest
from app.storage.repos.base import SqlAlchemyRepository


class ApprovalRequestRepository(SqlAlchemyRepository[ApprovalRequest]):
    model = ApprovalRequest

    def list_for_task(self, task_id: str) -> list[ApprovalRequest]:
        statement = select(ApprovalRequest).where(ApprovalRequest.task_id == task_id)
        return list(self.session.scalars(statement))
