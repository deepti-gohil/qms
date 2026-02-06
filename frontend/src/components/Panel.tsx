import type { ReactNode } from "react";
import { cn } from "@/ui/cn";
import { panelStyles } from "@/ui/styles";

export function Panel(props: { children: ReactNode; className?: string; padding?: "sm" | "md" }) {
  return (
    <div className={cn(panelStyles({ padding: props.padding }), props.className)}>
      {props.children}
    </div>
  );
}
