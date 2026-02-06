import type { ReactNode } from "react";

export function Meta(props: { label: string; value: ReactNode }) {
  return (
    <div className="flex items-center gap-2">
      <div className="text-xs text-neutral-500">{props.label}:</div>
      <div className="text-sm text-neutral-700">{props.value}</div>
    </div>
  );
}
