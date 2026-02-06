import type { ReactNode } from "react";
import { Panel } from "@/components/Panel";

export function StatusStrip(props: { children: ReactNode }) {
  return (
    <Panel className="mb-5" padding="md">
      <div className="flex flex-wrap items-center gap-3">{props.children}</div>
    </Panel>
  );
}
