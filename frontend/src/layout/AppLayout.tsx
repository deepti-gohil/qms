import { Outlet } from "react-router-dom";
import { Sidebar } from "@/layout/Sidebar";
import { Topbar } from "@/layout/Topbar";

export function AppLayout() {
  return (
    <div className="min-h-screen bg-neutral-50 text-neutral-900">
      <Topbar />
      <div className="mx-auto flex max-w-7xl">
        <Sidebar />
        <main className="min-h-[calc(100vh-57px)] flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
