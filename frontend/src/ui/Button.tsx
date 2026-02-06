import type { ButtonHTMLAttributes } from "react";
import { cn } from "@/ui/cn";
import { buttonStyles } from "@/ui/styles";

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md";
};

export function Button({ className, variant, size, ...props }: Props) {
  return (
    <button
      className={cn(buttonStyles({ variant, size }), className)}
      {...props}
    />
  );
}
