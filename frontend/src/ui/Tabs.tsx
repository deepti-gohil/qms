import { cn } from "@/ui/cn";
import type { ReactNode } from "react";

export function Tabs(props: { defaultValue: string; children: ReactNode; className?: string }) {
  return <div className={cn("space-y-3", props.className)}>{props.children}</div>;
}

export function TabsList(props: { children: ReactNode }) {
  return (
    <div className="inline-flex gap-2 rounded-2xl border border-neutral-200 bg-white p-1">
      {props.children}
    </div>
  );
}

export function TabsTrigger(props: { active: boolean; onClick: () => void; children: ReactNode }) {
  return (
    <button
      onClick={props.onClick}
      className={cn(
        "rounded-xl px-3 py-1.5 text-sm border transition",
        props.active
          ? "bg-sky-50 text-sky-800 border-sky-300"
          : "bg-white text-neutral-700 border-neutral-200 hover:bg-sky-50/30"
      )}
      type="button"
    >
      {props.children}
    </button>
  );
}

export function TabsContent(props: { active: boolean; children: ReactNode }) {
  if (!props.active) return null;
  return <div>{props.children}</div>;
}
