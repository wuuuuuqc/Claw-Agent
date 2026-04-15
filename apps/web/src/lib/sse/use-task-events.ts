import { startTransition, useEffect, useRef, useState } from "react";

import {
  TaskEventMessage,
  TaskEventSubscription,
  subscribeTaskEvents,
} from "./task-events";


type TaskEventStatus = "idle" | "connecting" | "open" | "closed" | "error";

interface TaskEventsState {
  status: TaskEventStatus;
  events: TaskEventMessage[];
  errorMessage: string | null;
}

const INITIAL_STATE: TaskEventsState = {
  status: "idle",
  events: [],
  errorMessage: null,
};


export function useTaskEvents(taskId: string) {
  const subscriptionRef = useRef<TaskEventSubscription | null>(null);
  const lastSequenceRef = useRef<number | undefined>(undefined);
  const [state, setState] = useState<TaskEventsState>(INITIAL_STATE);

  useEffect(() => {
    return () => {
      subscriptionRef.current?.close();
      subscriptionRef.current = null;
    };
  }, []);

  function disconnect() {
    subscriptionRef.current?.close();
    subscriptionRef.current = null;
    setState((current) => ({
      ...current,
      status: current.status === "error" ? "error" : "closed",
    }));
  }

  function connect() {
    if (subscriptionRef.current) {
      subscriptionRef.current.close();
    }

    setState((current) => ({
      ...current,
      status: "connecting",
      errorMessage: null,
    }));

    subscriptionRef.current = subscribeTaskEvents(
      taskId,
      {
        onOpen: () => {
          setState((current) => ({
            ...current,
            status: "open",
            errorMessage: null,
          }));
        },
        onMessage: (event) => {
          lastSequenceRef.current = event.sequenceNo;
          startTransition(() => {
            setState((current) => ({
              ...current,
              events: [...current.events, event],
            }));
          });
        },
        onError: (message) => {
          setState((current) => ({
            ...current,
            status: "error",
            errorMessage: message,
          }));
        },
        onClose: () => {
          setState((current) => ({
            ...current,
            status: current.status === "error" ? "error" : "closed",
          }));
        },
      },
      {
        lastSequenceNo: lastSequenceRef.current,
      },
    );
  }

  return {
    connect,
    disconnect,
    errorMessage: state.errorMessage,
    events: state.events,
    status: state.status,
  };
}
