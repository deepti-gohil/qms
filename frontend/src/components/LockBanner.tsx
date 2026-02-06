export function LockBanner(props: { text?: string }) {
  return (
    <div className="rounded-2xl border border-neutral-200 bg-neutral-50 p-4 text-sm text-neutral-700">
      <div className="font-medium">Locked record</div>
      <div className="text-neutral-600">
        {props.text ?? "Approved data is immutable. Changes require a new revision."}
      </div>
    </div>
  );
}
