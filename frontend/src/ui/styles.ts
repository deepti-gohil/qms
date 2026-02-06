import { cva } from "class-variance-authority";

export const buttonStyles = cva(
  "inline-flex items-center justify-center rounded-xl px-4 py-2 text-sm font-medium transition border focus:outline-none focus:ring-2 focus:ring-sky-300 focus:ring-offset-1",
  {
    variants: {
      variant: {
        primary: "bg-sky-100 text-sky-900 border-sky-400 hover:bg-sky-200 shadow-sm",
        secondary: "bg-white text-sky-700 border-sky-300 hover:bg-sky-50",
        ghost: "bg-transparent text-sky-700 border-transparent hover:bg-sky-50",
        danger: "bg-rose-100 text-rose-900 border-rose-400 hover:bg-rose-200 shadow-sm",
      },
      size: {
        sm: "px-3 py-1.5 text-xs",
        md: "px-4 py-2 text-sm",
      },
    },
    defaultVariants: {
      variant: "primary",
      size: "md",
    },
  }
);

export const badgeStyles = cva("rounded-xl border px-2.5 py-1 text-xs font-medium", {
  variants: {
    tone: {
      neutral: "border-neutral-200 bg-white text-neutral-700",
      muted: "border-neutral-200 bg-neutral-100 text-neutral-700",
      info: "border-sky-200 bg-sky-50 text-sky-800",
      success: "border-emerald-200 bg-emerald-50 text-emerald-800",
      warning: "border-amber-200 bg-amber-50 text-amber-800",
      danger: "border-rose-200 bg-rose-50 text-rose-800",
    },
  },
  defaultVariants: {
    tone: "neutral",
  },
});

export const panelStyles = cva("rounded-2xl border border-neutral-200 bg-white", {
  variants: {
    padding: {
      sm: "p-3",
      md: "p-4",
    },
  },
  defaultVariants: { padding: "md" },
});

export const inputStyles = cva(
  "w-full rounded-xl border border-neutral-200 bg-white px-3 py-2 text-sm outline-none transition focus:border-sky-300 focus:ring-2 focus:ring-sky-200"
);
