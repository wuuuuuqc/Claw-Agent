export function WikiPage() {
  return (
    <section className="page">
      <header className="page__header">
        <span className="route-kicker">Route /wiki</span>
        <h2>Wiki Surface Skeleton</h2>
        <p>这里先把 wiki 页面列表、revision 浏览和后续 proposal 应用入口的容器准备好。</p>
      </header>

      <div className="card-grid">
        <article className="section-card">
          <h3>Wiki Page List</h3>
          <p className="muted">后续会接工作空间下的页面列表和最近更新摘要。</p>
        </article>
        <article className="section-card">
          <h3>Revision Trail</h3>
          <p className="muted">后续会接 revision 历史、来源信息和 proposal 落地记录。</p>
        </article>
        <article className="section-card">
          <h3>Editor Entry</h3>
          <p className="muted">后续会接手动编辑与 proposal apply / reject 流。</p>
        </article>
      </div>
    </section>
  );
}
