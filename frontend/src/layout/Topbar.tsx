export function Topbar() {
  // Later: read from auth/session
  const org = "Demo Pharma Pvt Ltd";
  const env = "Local";
  const user = "QA Manager";

  return (
    <div className="sticky top-0 z-20 border-b border-neutral-200 bg-white">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-3">
        <div className="flex items-center gap-3">
          <div className="text-sm font-semibold text-sky-800">Pharma QMS</div>
          <div className="text-xs text-neutral-500">Paper-first • Audit-correct</div>
        </div>

        <div className="flex items-center gap-3 text-xs text-neutral-600">
          <div className="rounded-xl border border-neutral-200 bg-white px-3 py-1">
            Org: <span className="font-medium text-neutral-900">{org}</span>
          </div>
          <div className="rounded-xl border border-neutral-200 bg-white px-3 py-1">
            Env: <span className="font-medium text-neutral-900">{env}</span>
          </div>
          <div className="rounded-xl border border-neutral-200 bg-white px-3 py-1">
            User: <span className="font-medium text-neutral-900">{user}</span>
          </div>
        </div>
      </div>
      <div className="h-0.5 bg-sky-100" />
    </div>
  );
}
