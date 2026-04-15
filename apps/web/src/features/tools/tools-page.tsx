export function ToolsPage() {
  return (
    <section className="page">
      <header className="page__header">
        <span className="route-kicker">Route /tools</span>
        <h2>Tool Management Skeleton</h2>
        <p>
          这里先承接工具定义、启停和健康检查结果的展示骨架，后续连接 API 与 MCP 配置。
        </p>
      </header>

      <div className="card-grid">
        <article className="section-card">
          <h3>Native Tools</h3>
          <p className="muted">内建工具会先作为只读平台资源接入这里。</p>
        </article>
        <article className="section-card">
          <h3>MCP Tools</h3>
          <p className="muted">后续会接外部 RAG MCP 工具的连通性测试与状态反馈。</p>
        </article>
        <article className="section-card">
          <h3>Local Registered Tools</h3>
          <p className="muted">本地注册工具的非敏感配置和风险标签会在这里展示。</p>
        </article>
      </div>
    </section>
  );
}
