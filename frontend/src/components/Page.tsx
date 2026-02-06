import { ReactNode } from "react";
import { Button } from "@/ui/Button";
import { Link, useLocation } from "react-router-dom";
import { cn } from "@/ui/cn";

function NavLink({ to, label }: { to: string; label: string }) {
  const loc = useLocation();
  const active = loc.pathname === to || (to !== "/" && loc.pathname.startsWith(to));
  return (
    <Link
      to={to}
      className={cn(
        "rounded-xl px-3 py-2 text-sm border",
        active ? "bg-neutral-900 text-white border-neutral-900" : "bg-white text-neutral-900 border-neutral-200 hover:bg-neutral-50"
      )}
    >
      {label}
    </Link>
  );
}

export function Page(props: { title: string; children: ReactNode; right?: ReactNode }) {
  return (
    <div className="min-h-screen bg-neutral-50 text-neutral-900">
      <div className="mx-auto max-w-6xl p-6 space-y-6">
        <div className="flex items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="text-2xl font-semibold">{props.title}</div>
            <div className="flex gap-2">
              <NavLink to="/sops" label="SOPs" />
              <NavLink to="/evidence" label="Evidence" />
            </div>
          </div>
          <div className="flex gap-2">{props.right}</div>
        </div>
        <div className="space-y-6">{props.children}</div>
      </div>
    </div>
  );
}
