import { apiBaseUrl } from "../env";


export interface TaskEventMessage {
  sequenceNo: number;
  eventType: string;
  occurredAt?: string;
  correlationId?: string | null;
  payload?: Record<string, unknown>;
}

export interface TaskEventHandlers {
  onOpen?: () => void;
  onMessage?: (event: TaskEventMessage) => void;
  onError?: (message: string) => void;
  onClose?: () => void;
}

export interface SubscribeTaskEventsOptions {
  lastSequenceNo?: number;
}

export interface TaskEventSubscription {
  close: () => void;
}

interface RawTaskEvent {
  sequence_no: number;
  event_type: string;
  occurred_at?: string;
  correlation_id?: string | null;
  payload?: Record<string, unknown>;
}

export function subscribeTaskEvents(
  taskId: string,
  handlers: TaskEventHandlers,
  options: SubscribeTaskEventsOptions = {},
): TaskEventSubscription {
  const streamUrl = new URL(`/tasks/${taskId}/events/stream`, apiBaseUrl);

  if (typeof options.lastSequenceNo === "number") {
    streamUrl.searchParams.set("after", String(options.lastSequenceNo));
  }

  const eventSource = new EventSource(streamUrl);

  eventSource.onopen = () => {
    handlers.onOpen?.();
  };

  eventSource.onmessage = (message) => {
    try {
      const raw = JSON.parse(message.data) as RawTaskEvent;

      handlers.onMessage?.({
        sequenceNo: raw.sequence_no,
        eventType: raw.event_type,
        occurredAt: raw.occurred_at,
        correlationId: raw.correlation_id ?? null,
        payload: raw.payload ?? {},
      });
    } catch {
      handlers.onError?.("Received a non-JSON task event payload.");
    }
  };

  eventSource.onerror = () => {
    handlers.onError?.("Task event stream disconnected or failed.");
  };

  return {
    close: () => {
      eventSource.close();
      handlers.onClose?.();
    },
  };
}
