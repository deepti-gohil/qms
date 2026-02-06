import { cn } from "@/ui/cn";
import type { HTMLAttributes, TableHTMLAttributes } from "react";

export function TableWrap(props: HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      {...props}
      className={cn(
        "w-full max-w-full overflow-x-auto rounded-2xl border border-neutral-200 bg-white",
        props.className
      )}
    />
  );
}

export function Table(props: TableHTMLAttributes<HTMLTableElement>) {
  return (
    <table
      {...props}
      className={cn(
        // ✅ table-fixed lets columns shrink predictably inside container
        // ✅ w-full uses the container width, not content width
        "w-full table-fixed border-separate border-spacing-0 text-sm",
        props.className
      )}
    />
  );
}

export function THead(props: HTMLAttributes<HTMLTableSectionElement>) {
  return <thead {...props} className={cn("text-xs text-neutral-600", props.className)} />;
}

export function TBody(props: HTMLAttributes<HTMLTableSectionElement>) {
  return <tbody {...props} className={cn("", props.className)} />;
}

export function TR(props: HTMLAttributes<HTMLTableRowElement>) {
  return <tr {...props} className={cn("group", props.className)} />;
}

export function TH(props: HTMLAttributes<HTMLTableCellElement>) {
  return (
    <th
      {...props}
      className={cn(
        "bg-neutral-50 px-3 py-2 text-left font-medium border-b border-neutral-200 first:rounded-tl-2xl last:rounded-tr-2xl",
        // ✅ allow header to wrap instead of forcing width
        "whitespace-normal break-words",
        // ✅ important: let column shrink under table-fixed
        "w-0",
        props.className
      )}
    />
  );
}

export function TD(props: HTMLAttributes<HTMLTableCellElement>) {
  return (
    <td
      {...props}
      className={cn(
        "px-3 py-2 border-b border-neutral-200 bg-white group-hover:bg-sky-50/40 transition",
        // ✅ allow shrink
        "w-0 min-w-0",
        // ✅ stop long text from blowing up width
        "whitespace-normal break-words",
        props.className
      )}
    />
  );
}
