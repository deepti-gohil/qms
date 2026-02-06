import type { ReactNode } from "react";
import { cn } from "@/ui/cn";

export function Section(props: { title: string; subtitle?: string; right?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <div className={cn("space-y-3", props.className)}>
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="text-sm font-medium text-neutral-900">{props.title}</div>
          {props.subtitle ? <div className="text-sm text-neutral-600">{props.subtitle}</div> : null}
        </div>
        {props.right ? <div className="shrink-0">{props.right}</div> : null}
      </div>
      {props.children}
    </div>
  );
}
