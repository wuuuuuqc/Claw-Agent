from __future__ import annotations

from sqlalchemy import desc, select

from app.storage.models import Task, TaskEvent, TaskPlan, TaskResult
from app.storage.repos.base import SqlAlchemyRepository


class TaskRepository(SqlAlchemyRepository[Task]):
    model = Task

    def list_by_workspace(self, workspace_id: str) -> list[Task]:
        statement = select(Task).where(Task.workspace_id == workspace_id)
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

    def list_for_task(self, task_id: str) -> list[TaskEvent]:
        statement = (
            select(TaskEvent)
            .where(TaskEvent.task_id == task_id)
            .order_by(TaskEvent.sequence_no.asc())
        )
        return list(self.session.scalars(statement))


class TaskResultRepository(SqlAlchemyRepository[TaskResult]):
    model = TaskResult

    def get_for_task(self, task_id: str) -> TaskResult | None:
        statement = select(TaskResult).where(TaskResult.task_id == task_id)
        return self.session.scalar(statement)
