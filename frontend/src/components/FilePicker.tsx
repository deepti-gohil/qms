import { useRef } from "react";
import { Button } from "@/ui/Button";

export function FilePicker(props: {
  accept?: string;
  label?: string;
  onPick: (f: File) => void;
}) {
  const ref = useRef<HTMLInputElement | null>(null);
  return (
    <div className="rounded-2xl border border-neutral-200 bg-white p-4 flex items-center justify-between gap-3">
      <div className="min-w-0">
        <div className="text-sm font-medium">{props.label ?? "Choose file"}</div>
        <div className="text-xs text-neutral-500">Select a file to upload</div>
      </div>
      <div>
        <input
          ref={ref}
          type="file"
          accept={props.accept}
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) props.onPick(f);
            e.currentTarget.value = "";
          }}
        />
        <Button variant="secondary" onClick={() => ref.current?.click()}>
          Choose file
        </Button>
      </div>
    </div>
  );
}
