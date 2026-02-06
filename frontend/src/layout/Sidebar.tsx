import { NavLink } from "react-router-dom";
import { cn } from "@/ui/cn";

const items = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/sops", label: "SOPs" },
  { to: "/executions", label: "Executions" },
  { to: "/batches", label: "Batches" },
  { to: "/deviations", label: "Deviations" },
  { to: "/capa", label: "CAPA" },
  { to: "/change-control", label: "Change Control" },
  { to: "/training", label: "Training" },
  { to: "/evidence", label: "Evidence" },
  { to: "/audit", label: "Audit Trail" },
  { to: "/users", label: "Users & Roles" },
];

export function Sidebar() {
  return (
    <div className="h-[calc(100vh-57px)] w-64 shrink-0 border-r border-neutral-200 bg-white">
      <div className="p-4">
        <div className="mb-3 text-xs font-medium uppercase tracking-wide text-neutral-500">
          Modules
        </div>

        <div className="space-y-1">
          {items.map((it) => (
            <NavLink
              key={it.to}
              to={it.to}
              className={({ isActive }) =>
                cn(
                  "block rounded-xl border px-3 py-2 text-sm transition",
                  isActive
                    ? "border-sky-300 bg-sky-50 text-sky-800"
                    : "border-neutral-200 bg-white text-neutral-700 hover:bg-sky-50/30"
                )
              }
            >
              {it.label}
            </NavLink>
          ))}
        </div>
      </div>
    </div>
  );
}
