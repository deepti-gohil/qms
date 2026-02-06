import type { HTMLAttributes } from "react";
import { cn } from "@/ui/cn";
import { panelStyles } from "@/ui/styles";

export function Card(props: HTMLAttributes<HTMLDivElement>) {
  return <div {...props} className={cn(panelStyles({ padding: "md" }), props.className)} />;
}

export function CardContent(props: HTMLAttributes<HTMLDivElement>) {
  return <div {...props} className={cn("p-4", props.className)} />;
}
