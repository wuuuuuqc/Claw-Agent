import { Link } from "react-router-dom";


const WORKSPACE_CARDS = [
  {
    title: "Repo Reading Lab",
    summary: "面向公开 Git 仓库解读与 wiki 沉淀的主工作空间壳。",
    route: "/workspaces/demo",
  },
  {
    title: "Task Replay Shelf",
    summary: "任务详情页之后会在这里串起回放、审批与最终结果。",
    route: "/tasks/demo-task",
  },
  {
    title: "Knowledge Draft Pad",
    summary: "wiki 页面骨架会承接 proposal、revision 与手动编辑。",
    route: "/wiki",
  },
];


export function WorkspacesPage() {
  return (
    <section className="page">
      <header className="page__header">
        <span className="route-kicker">Route /workspaces</span>
        <h2>Workspace Navigation Skeleton</h2>
        <p>
          当前阶段先把工作空间列表、跳转入口和后续用户路径的主导航骨架搭起来。
        </p>
      </header>

      <div className="hero-grid">
        <article className="hero-card">
          <h3>当前落点</h3>
          <ul>
            <li>Workspace 列表页与跳转骨架</li>
            <li>从列表页进入 workbench 的主入口</li>
            <li>与后续任务详情、wiki、tools 的导航联动</li>
          </ul>
        </article>
        <article className="hero-card">
          <h3>后续将承接</h3>
          <ul>
            <li>创建 workspace</li>
            <li>最近任务与最近更新 wiki 摘要</li>
            <li>多 workspace 场景下的主导航状态</li>
          </ul>
        </article>
      </div>

      <div className="card-grid">
        {WORKSPACE_CARDS.map((card) => (
          <article key={card.title} className="section-card">
            <h3>{card.title}</h3>
            <p className="muted">{card.summary}</p>
            <div className="cta-row">
              <Link className="button button--primary" to={card.route}>
                打开骨架页面
              </Link>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
