import type { ReactNode } from "react";

export function DataItem(props: { title: ReactNode; subtitle?: ReactNode; right?: ReactNode }) {
  return (
    <div className="rounded-xl border border-neutral-200 bg-white p-3">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="text-sm font-medium text-neutral-900">{props.title}</div>
          {props.subtitle ? (
            <div className="mt-0.5 text-xs text-neutral-500">{props.subtitle}</div>
          ) : null}
        </div>
        {props.right ? <div className="shrink-0">{props.right}</div> : null}
      </div>
    </div>
  );
}
