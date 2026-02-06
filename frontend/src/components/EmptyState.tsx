import type { ReactNode } from "react";
import { cn } from "@/ui/cn";

export function EmptyState(props: {
  title: string;
  description?: string;
  icon?: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-dashed border-neutral-200 bg-neutral-50 p-6 text-center",
        props.className
      )}
    >
      {props.icon ? <div className="mx-auto mb-3 w-fit">{props.icon}</div> : null}
      <div className="text-sm font-medium text-neutral-900">{props.title}</div>
      {props.description ? (
        <div className="mt-1 text-sm text-neutral-600">{props.description}</div>
      ) : null}
    </div>
  );
}
