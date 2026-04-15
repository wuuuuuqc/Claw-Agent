from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.storage import StorageRuntime
from app.storage.models import TaskEvent
from app.storage.repos import TaskEventRepository

from app.events.broker import TaskEventBroker


@dataclass(frozen=True)
class TaskEventRecord:
    task_id: str
    event_type: str
    phase: str
    summary: str
    payload: dict[str, object]
    correlation_id: str | None = None


class TaskEventService:
    def __init__(
        self,
        *,
        storage: StorageRuntime,
        broker: TaskEventBroker,
        poll_interval_seconds: float = 0.25,
        idle_timeout_seconds: float = 1.0,
    ) -> None:
        self.storage = storage
        self.broker = broker
        self.poll_interval_seconds = poll_interval_seconds
        self.idle_timeout_seconds = idle_timeout_seconds

    def record_event(
        self,
        *,
        session: Session,
        record: TaskEventRecord,
    ) -> TaskEvent:
        repository = TaskEventRepository(session)
        return repository.add(
            TaskEvent(
                task_id=record.task_id,
                sequence_no=repository.next_sequence_no(record.task_id),
                event_type=record.event_type,
                phase=record.phase,
                summary=record.summary,
                correlation_id=record.correlation_id,
                payload=record.payload,
            )
        )

    def publish_many(self, events: list[TaskEvent]) -> None:
        if not events:
            return
        self.broker.publish_many(events)

    def list_events(
        self,
        task_id: str,
        *,
        after_sequence_no: int | None = None,
        limit: int = 100,
    ) -> list[TaskEvent]:
        session = self.storage.session()
        try:
            return TaskEventRepository(session).list_for_task(
                task_id,
                after_sequence_no=after_sequence_no,
                limit=limit,
            )
        finally:
            session.close()

    def stream_events(
        self,
        task_id: str,
        *,
        after_sequence_no: int | None = None,
    ) -> Iterator[TaskEvent]:
        last_sequence_no = after_sequence_no or 0
        subscription = self.broker.subscribe(task_id)
        try:
            session = self.storage.session()
            try:
                backlog = TaskEventRepository(session).list_for_task(
                    task_id,
                    after_sequence_no=last_sequence_no,
                )
            finally:
                session.close()

            for event in backlog:
                last_sequence_no = event.sequence_no
                yield event

            idle_elapsed = 0.0
            while idle_elapsed < self.idle_timeout_seconds:
                event = subscription.get(timeout=self.poll_interval_seconds)
                if event is None:
                    idle_elapsed += self.poll_interval_seconds
                    continue

                idle_elapsed = 0.0
                if event.sequence_no <= last_sequence_no:
                    continue

                last_sequence_no = event.sequence_no
                yield event
        finally:
            subscription.close()
