import type { InputHTMLAttributes } from "react";
import { cn } from "@/ui/cn";
import { inputStyles } from "@/ui/styles";

export function Input(props: InputHTMLAttributes<HTMLInputElement>) {
  return <input {...props} className={cn(inputStyles(), props.className)} />;
}
