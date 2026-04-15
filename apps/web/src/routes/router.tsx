import { Navigate, createBrowserRouter } from "react-router-dom";

import { TaskDetailPage } from "../features/tasks/task-detail-page";
import { ToolsPage } from "../features/tools/tools-page";
import { WikiPage } from "../features/wiki/wiki-page";
import { WorkbenchPage } from "../features/workbench/workbench-page";
import { WorkspacesPage } from "../features/workspaces/workspaces-page";
import { RootLayout } from "./root-layout";


export const router = createBrowserRouter([
  {
    path: "/",
    element: <RootLayout />,
    children: [
      {
        index: true,
        element: <Navigate to="/workspaces" replace />,
      },
      {
        path: "workspaces",
        element: <WorkspacesPage />,
      },
      {
        path: "workspaces/:workspaceId",
        element: <WorkbenchPage />,
      },
      {
        path: "tasks/:taskId",
        element: <TaskDetailPage />,
      },
      {
        path: "wiki",
        element: <WikiPage />,
      },
      {
        path: "tools",
        element: <ToolsPage />,
      },
    ],
  },
]);
