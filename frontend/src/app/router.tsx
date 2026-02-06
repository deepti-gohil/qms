import { createBrowserRouter } from "react-router-dom";
import { AppLayout } from "@/layout/AppLayout";

import DashboardPage from "@/pages/DashboardPage";
import SopListPage from "@/pages/SopListPage";
import SopUploadPage from "@/pages/SopUploadPage";
import SopDetailPage from "@/pages/SopDetailPage";
import SopRevisionListPage from "@/pages/SopRevisionListPage";
import EvidencePage from "@/pages/EvidencePage";

import ExecutionsPage from "@/pages/ExecutionsPage";
import BatchesPage from "@/pages/BatchesPage";
import DeviationsPage from "@/pages/DeviationsPage";
import CapaPage from "@/pages/CapaPage";
import ChangeControlPage from "@/pages/ChangeControlPage";
import TrainingPage from "@/pages/TrainingPage";
import AuditTrailPage from "@/pages/AuditTrailPage";
import UsersPage from "@/pages/UsersPage";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppLayout />,
    children: [
      { index: true, element: <DashboardPage /> },

      { path: "dashboard", element: <DashboardPage /> },

      { path: "sops", element: <SopListPage /> },
      { path: "sops/upload", element: <SopUploadPage /> },
      { path: "sops/update/:sopId", element: <SopUploadPage /> },
      { path: "sops/:sopId", element: <SopDetailPage /> },
      { path: "sops/:sopId/revisions", element: <SopRevisionListPage /> },

      { path: "executions", element: <ExecutionsPage /> },
      { path: "batches", element: <BatchesPage /> },
      { path: "deviations", element: <DeviationsPage /> },
      { path: "capa", element: <CapaPage /> },
      { path: "change-control", element: <ChangeControlPage /> },
      { path: "training", element: <TrainingPage /> },

      { path: "evidence", element: <EvidencePage /> },
      { path: "audit", element: <AuditTrailPage /> },
      { path: "users", element: <UsersPage /> },
    ],
  },
]);
