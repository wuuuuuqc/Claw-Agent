import { useParams } from "react-router-dom";


export function WorkbenchPage() {
  const { workspaceId = "demo" } = useParams();

  return (
    <section className="page">
      <header className="page__header">
        <span className="route-kicker">Route /workspaces/{workspaceId}</span>
        <h2>Workbench Shell</h2>
        <p>
          这里先承接工作台的三区结构: 任务输入、计划与审批、执行与结果观察。
        </p>
      </header>

      <div className="card-grid">
        <article className="section-card">
          <h3>Conversation / Task Input</h3>
          <p className="muted">
            后续会接自然语言目标输入、任务类型提示与结构化参数补充。
          </p>
          <dl className="meta-list">
            <div>
              <dt>Workspace</dt>
              <dd>{workspaceId}</dd>
            </div>
            <div>
              <dt>Primary task type</dt>
              <dd>`repo_insight`</dd>
            </div>
          </dl>
        </article>

        <article className="section-card">
          <h3>Plan / Approval Column</h3>
          <p className="muted">
            后续会接 `TaskPlan` 展示、`plan_confirmation` 审批和风险提示。
          </p>
          <div className="status-row">
            <span className="chip">Planner visible</span>
            <span className="chip">Approval centered</span>
          </div>
        </article>

        <article className="section-card">
          <h3>Execution / Result Column</h3>
          <p className="muted">
            后续会接任务事件流、当前结果摘要和 wiki 建议入口。
          </p>
          <div className="status-row">
            <span className="chip">SSE ready</span>
            <span className="chip">Wiki sink later</span>
          </div>
        </article>
      </div>
    </section>
  );
}
