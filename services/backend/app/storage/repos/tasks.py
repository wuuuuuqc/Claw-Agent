from __future__ import annotations

from sqlalchemy import desc, func, select

from app.storage.models import Task, TaskEvent, TaskPlan, TaskResult
from app.storage.repos.base import SqlAlchemyRepository


class TaskRepository(SqlAlchemyRepository[Task]):
    model = Task

    def list_by_workspace(self, workspace_id: str) -> list[Task]:
        statement = select(Task).where(Task.workspace_id == workspace_id)
        return list(self.session.scalars(statement))

    def list_by_status(
        self,
        status: str,
        *,
        limit: int | None = None,
    ) -> list[Task]:
        statement = (
            select(Task)
            .where(Task.status == status)
            .order_by(Task.created_at.asc())
        )
        if limit is not None:
            statement = statement.limit(limit)
        return list(self.session.scalars(statement))


class TaskPlanRepository(SqlAlchemyRepository[TaskPlan]):
    model = TaskPlan

    def get_current_for_task(self, task_id: str) -> TaskPlan | None:
        statement = (
            select(TaskPlan)
            .where(TaskPlan.task_id == task_id)
            .order_by(desc(TaskPlan.version))
        )
        return self.session.scalars(statement).first()


class TaskEventRepository(SqlAlchemyRepository[TaskEvent]):
    model = TaskEvent

    def next_sequence_no(self, task_id: str) -> int:
        statement = select(func.max(TaskEvent.sequence_no)).where(
            TaskEvent.task_id == task_id
        )
        current_max = self.session.scalar(statement)
        return (current_max or 0) + 1

    def list_for_task(
        self,
        task_id: str,
        *,
        after_sequence_no: int | None = None,
        limit: int | None = None,
    ) -> list[TaskEvent]:
        statement = select(TaskEvent).where(TaskEvent.task_id == task_id)
        if after_sequence_no is not None:
            statement = statement.where(TaskEvent.sequence_no > after_sequence_no)

        statement = statement.order_by(TaskEvent.sequence_no.asc())
        if limit is not None:
            statement = statement.limit(limit)

        return list(self.session.scalars(statement))


class TaskResultRepository(SqlAlchemyRepository[TaskResult]):
    model = TaskResult

    def get_for_task(self, task_id: str) -> TaskResult | None:
        statement = select(TaskResult).where(TaskResult.task_id == task_id)
        return self.session.scalar(statement)
