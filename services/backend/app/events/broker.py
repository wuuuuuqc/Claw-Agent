from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from queue import Empty, Queue
from threading import Lock

from app.storage.models import TaskEvent


class TaskEventSubscription:
    def __init__(
        self,
        *,
        broker: TaskEventBroker,
        task_id: str,
        channel: Queue[TaskEvent],
    ) -> None:
        self._broker = broker
        self._task_id = task_id
        self._channel = channel
        self._closed = False

    def get(self, *, timeout: float) -> TaskEvent | None:
        try:
            return self._channel.get(timeout=timeout)
        except Empty:
            return None

    def close(self) -> None:
        if self._closed:
            return
        self._broker.unsubscribe(self._task_id, self._channel)
        self._closed = True


class TaskEventBroker:
    def __init__(self) -> None:
        self._lock = Lock()
        self._subscribers: dict[str, list[Queue[TaskEvent]]] = defaultdict(list)

    def subscribe(self, task_id: str) -> TaskEventSubscription:
        channel: Queue[TaskEvent] = Queue()
        with self._lock:
            self._subscribers[task_id].append(channel)

        return TaskEventSubscription(
            broker=self,
            task_id=task_id,
            channel=channel,
        )

    def publish(self, event: TaskEvent) -> None:
        with self._lock:
            channels = list(self._subscribers.get(event.task_id, []))

        for channel in channels:
            channel.put(event)

    def publish_many(self, events: Iterable[TaskEvent]) -> None:
        for event in events:
            self.publish(event)

    def unsubscribe(self, task_id: str, channel: Queue[TaskEvent]) -> None:
        with self._lock:
            channels = self._subscribers.get(task_id)
            if not channels:
                return

            try:
                channels.remove(channel)
            except ValueError:
                return

            if not channels:
                self._subscribers.pop(task_id, None)
