import { badgeStyles } from "@/ui/styles";

type Status =
  | "draft"
  | "in_review"
  | "approved"
  | "effective"
  | "obsolete"
  | "superseded"
  | "open"
  | "closed"
  | "overdue"
  | string;

function toneFor(status: string) {
  const s = (status ?? "").toLowerCase();
  if (s === "approved" || s === "effective") return "success";
  if (s === "in_review") return "warning";
  if (s === "obsolete" || s === "superseded") return "muted";
  if (s === "open") return "info";
  if (s === "closed") return "muted";
  if (s === "overdue") return "danger";
  return "neutral";
}

export function StatusBadge({ status }: { status: Status }) {
  return <span className={badgeStyles({ tone: toneFor(status) as any })}>{status}</span>;
}
