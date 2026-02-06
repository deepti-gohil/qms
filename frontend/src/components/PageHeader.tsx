import { ReactNode } from "react";

export function PageHeader(props: {
  title: string;
  subtitle?: string;
  right?: ReactNode;
}) {
  return (
    <div className="mb-5 flex items-start justify-between gap-4">
      <div className="space-y-1">
        <div className="text-2xl font-semibold">{props.title}</div>
        {props.subtitle ? (
          <div className="text-sm text-neutral-600">{props.subtitle}</div>
        ) : null}
      </div>
      <div className="flex gap-2">{props.right}</div>
    </div>
  );
}
