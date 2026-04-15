import { NavLink, Outlet, useLocation } from "react-router-dom";

import { apiBaseUrl } from "../lib/env";


const NAV_ITEMS = [
  { to: "/workspaces", label: "Workspaces", badge: "List" },
  { to: "/workspaces/demo", label: "Workbench", badge: "Live" },
  { to: "/tasks/demo-task", label: "Task Detail", badge: "Replay" },
  { to: "/wiki", label: "Wiki", badge: "Pages" },
  { to: "/tools", label: "Tools", badge: "Health" },
];


export function RootLayout() {
  const location = useLocation();

  return (
    <div className="shell">
      <aside className="shell__rail">
        <div className="shell__brand">
          <span className="eyebrow">Phase 1 / P1.2</span>
          <h1>Claw Agent Workbench</h1>
          <p>面向 workspace 的前端骨架，先承接导航、页面壳层、API 和 SSE。</p>
        </div>

        <nav className="nav-list" aria-label="Primary">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                isActive ? "nav-link nav-link--active" : "nav-link"
              }
            >
              <span>{item.label}</span>
              <span className="nav-link__badge">{item.badge}</span>
            </NavLink>
          ))}
        </nav>
      </aside>

      <main className="shell__body">
        <section className="shell__banner">
          <div>
            <strong>当前前端默认对接目标</strong>
            <span className="muted">
              API 基地址为 <code>{apiBaseUrl}</code>
            </span>
          </div>
          <div className="chip-row">
            <span className="chip">React + TypeScript + Vite</span>
            <span className="chip">React Router Shell</span>
            <span className="chip">SSE Ready</span>
            <span className="chip">Path: {location.pathname}</span>
          </div>
        </section>

        <Outlet />
      </main>
    </div>
  );
}
