import { useDeferredValue } from "react";
import { useParams } from "react-router-dom";

import { apiBaseUrl } from "../../lib/env";
import { useTaskEvents } from "../../lib/sse/use-task-events";


export function TaskDetailPage() {
  const { taskId = "demo-task" } = useParams();
  const { connect, disconnect, errorMessage, events, status } = useTaskEvents(taskId);
  const deferredEvents = useDeferredValue(events);

  return (
    <section className="page">
      <header className="page__header">
        <span className="route-kicker">Route /tasks/{taskId}</span>
        <h2>Task Replay Skeleton</h2>
        <p>
          这一页先接好任务事件 SSE 工具与状态同步入口，后续再补审批、工具调用和最终结果区块。
        </p>
      </header>

      <div className="task-grid">
        <article className="section-card">
          <h3>Task Event Stream</h3>
          <p className="muted">
            SSE 地址: <code>{apiBaseUrl}/tasks/{taskId}/events/stream</code>
          </p>

          <div className="status-row">
            <span className={`status-chip status-chip--${status}`}>status: {status}</span>
            {errorMessage ? <span className="status-chip status-chip--error">{errorMessage}</span> : null}
          </div>

          <div className="cta-row">
            <button className="button button--primary" onClick={connect} type="button">
              Connect SSE
            </button>
            <button className="button button--ghost" onClick={disconnect} type="button">
              Disconnect
            </button>
          </div>

          <div className="event-stream">
            {deferredEvents.length === 0 ? (
              <p className="event-stream__empty">
                当前还没有收到事件。等后端 SSE 接口接上后，这里会显示事件时间线。
              </p>
            ) : (
              <div className="event-stream__list">
                {deferredEvents.map((event) => (
                  <article className="event-item" key={`${event.sequenceNo}-${event.eventType}`}>
                    <div className="event-item__meta">
                      <strong>{event.eventType}</strong>
                      <span>#{event.sequenceNo}</span>
                      {event.correlationId ? <span>{event.correlationId}</span> : null}
                    </div>
                    <pre>{JSON.stringify(event.payload ?? {}, null, 2)}</pre>
                  </article>
                ))}
              </div>
            )}
          </div>
        </article>

        <article className="section-card">
          <h3>Read Model Targets</h3>
          <ul>
            <li>`GET /tasks/{taskId}`: 主读模型</li>
            <li>`GET /tasks/{taskId}/events`: 回放接口</li>
            <li>`GET /tasks/{taskId}/events/stream`: 实时 SSE</li>
          </ul>
        </article>
      </div>
    </section>
  );
}
