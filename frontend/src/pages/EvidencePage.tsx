import { useMutation } from "@tanstack/react-query";
import { uploadEvidence, downloadEvidenceUrl, getEvidence } from "@/api/evidence";
import { Button } from "@/ui/Button";
import { useState } from "react";
import { FilePicker } from "@/components/FilePicker";
import { PageHeader } from "@/components/PageHeader";
import { StatusStrip } from "@/components/StatusStrip";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";
import { Meta } from "@/components/Meta";

export default function EvidencePage() {
  const [lastId, setLastId] = useState<string | null>(null);
  const [lastMeta, setLastMeta] = useState<any>(null);

  const up = useMutation({
    mutationFn: uploadEvidence,
    onSuccess: async (ev) => {
      setLastId(ev.id);
      const meta = await getEvidence(ev.id);
      setLastMeta(meta);
    },
  });

  return (
    <div>
      <PageHeader
        title="Evidence"
        subtitle="Upload and download evidence files (PDFs). Linking to records comes next."
      />

      <StatusStrip>
        <Meta
          label="Tip"
          value={
            <span className="text-xs text-neutral-500">
              Evidence is the audit backbone. Later you’ll link evidence to SOPs, executions, deviations, and CAPA.
            </span>
          }
        />
      </StatusStrip>

      <Panel className="space-y-5">
        <Section
          title="Upload evidence"
          subtitle="Supported: PDF"
        >
          <FilePicker
            accept="application/pdf"
            label="Choose PDF"
            onPick={(f) => up.mutate(f)}
          />
          {up.error ? <div className="text-rose-700 text-sm">{up.error.message}</div> : null}
        </Section>

        <Section
          title="Last upload"
          subtitle="Quick access to the most recently uploaded evidence."
          right={
            lastId ? (
              <Button
                variant="secondary"
                onClick={() => window.open(downloadEvidenceUrl(lastId), "_blank")}
                type="button"
              >
                Download
              </Button>
            ) : null
          }
        >
          {lastId ? (
            <div className="space-y-2">
              <Meta label="Evidence ID" value={<span className="text-xs text-neutral-500">{lastId}</span>} />
              {lastMeta ? (
                <pre className="max-h-64 overflow-auto rounded-xl border border-neutral-200 bg-white p-3 text-xs">
                  {JSON.stringify(lastMeta, null, 2)}
                </pre>
              ) : (
                <div className="text-sm text-neutral-600">Loading metadata…</div>
              )}
            </div>
          ) : (
            <div className="text-sm text-neutral-600">Upload an evidence file to see details here.</div>
          )}
        </Section>
      </Panel>
    </div>
  );
}
