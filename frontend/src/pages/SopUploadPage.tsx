import { useMutation, useQueryClient, useQuery } from "@tanstack/react-query";
import { uploadSop, getSop, updateSopRevision } from "@/api/sops";
import { Input } from "@/ui/Input";
import { Button } from "@/ui/Button";
import { useRef, useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { PageHeader } from "@/components/PageHeader";
import { StatusStrip } from "@/components/StatusStrip";
import { StatusBadge } from "@/components/StatusBadge";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";
import { Meta } from "@/components/Meta";

export default function SopUploadPage() {
  const { sopId } = useParams();
  //if (!sopId) throw new Error("Missing sopId");

  const qc = useQueryClient();
  const nav = useNavigate();
  const fileRef = useRef<HTMLInputElement | null>(null);

  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [code, setCode] = useState("");
  const [version, setVersion] = useState("");
  const [effectiveDate, setEffectiveDate] = useState(""); // YYYY-MM-DD
  const [status, setStatus] = useState("draft");
  const [notes, setNotes] = useState("");

  const sop = useQuery({ queryKey: ["sop", sopId], queryFn: () => getSop(sopId ?? ""), enabled: !!sopId, });
  const isSopEditable = sopId ? sop.data && sop.data.status === "draft" : true;
  const updateSop = useMutation({
    mutationFn: async () => {
    //  if (!file) throw new Error("Please select a PDF file.");
      return updateSopRevision(sopId ?? "", {
        file: file ?? new File([], ""),
        title: title || null,
        code: code || null,
        version: version || null,
        effective_date: effectiveDate || null,
        status,
        notes
      });
    },
    onSuccess: async (sop:any) => {
      console.log("updateSop success", sop);
      await qc.invalidateQueries({ queryKey: ["sops"] });
      nav(`/sops/${sop.sop_id}`);
    },
  });
  const uploadNewSop = useMutation({
    mutationFn: async () => {
      if (!file) throw new Error("Please select a PDF file.");
      return uploadSop({
        file,
        title: title || null,
        code: code || null,
        version: version || null,
        effective_date: effectiveDate || null,
        status,
      });
    },
    onSuccess: async (sop) => {
      await qc.invalidateQueries({ queryKey: ["sops"] });
      nav(`/sops/${sop.id}`);
    },
  });

  useEffect(() => {
    if (!sopId) return;
    if (!sop.data) return;

    // Adjust these paths to match your getSop() response shape
    const s = sop.data;

    setTitle(s.title ?? "");
    setCode(s.code ?? "");
    setVersion(s.version ?? "");
    setEffectiveDate(s.effective_date ?? ""); // must be "YYYY-MM-DD"
    setStatus(s.status ?? "draft");

    // if notes are on revision, use that field instead
    // setNotes(s.notes ?? "");
  }, [sopId, sop.data]);


  return (
    <div>
      <PageHeader
        title={sopId ? "Update SOP" : "Upload SOP"} 
        subtitle={sopId ? "Update the SOP record and links the uploaded PDF as evidence." : "Creates an SOP record and links the uploaded PDF as evidence."}
      />

      <StatusStrip>
        <StatusBadge status={status} />
        <Meta label="Note" value={<span className="text-xs text-neutral-500">Status/revisions will be controlled via approvals (future).</span>} />
      </StatusStrip>

      <Panel>
        <div className="space-y-5">
          <Section title="SOP Details" subtitle="These fields help identify the SOP.">
            <>
              {(sopId && sop.isLoading) && <div>Loading...</div>}
              {(sopId && sop.isError) && <div className="text-rose-700">{String(sop.error)}</div>}  
            </>
            
          </Section>
          <Section
            title="SOP PDF"
            subtitle="Upload a PDF. The original evidence remains the audit source."
            right={
              <Button
                variant="secondary"
                onClick={() => fileRef.current?.click()}
                type="button"
              >
                Choose file
              </Button>
            }
          >
            <input
              ref={fileRef}
              type="file"
              accept="application/pdf"
              className="hidden"
              onChange={(e) => {
                const f = e.target.files?.[0] ?? null;
                setFile(f);
                e.currentTarget.value = "";
              }}
            />
            <div className="text-sm text-neutral-600">{file ? file.name : "No file selected"}</div>
          </Section>

          <Section title="Metadata" subtitle="These fields help identify the SOP.">
            <div className="grid gap-3 md:grid-cols-2">
              <div className="space-y-1.5">
                <div className="text-sm font-medium">Title</div>
                <Input
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g., Line Clearance SOP"  
                  disabled={!isSopEditable}
                />
              </div>

              <div className="space-y-1.5">
                <div className="text-sm font-medium">Code</div>
                <Input
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  placeholder="e.g., SOP-QA-001"  
                  disabled={!isSopEditable}
                />
              </div>

              <div className="space-y-1.5">
                <div className="text-sm font-medium">Version</div>
                <Input
                  value={version}
                  onChange={(e) => setVersion(e.target.value)}
                  placeholder="e.g., Rev 01"  
                  disabled={!isSopEditable}
                />
              </div>

              <div className="space-y-1.5">
                <div className="text-sm font-medium">Effective Date</div>
                <Input
                  type="date"
                  value={effectiveDate}
                  onChange={(e) => setEffectiveDate(e.target.value)}
                  disabled={!isSopEditable}
                />
              </div>

              {sopId && <div className="space-y-1.5">
                <div className="text-sm font-medium">Notes</div>
                <Input
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="e.g., Reason for updating sop"
                />
              </div>}

              <div className="space-y-1.5 md:col-span-2">
                <div className="text-sm font-medium">Status</div>
                <Input
                  value={status}
                  onChange={(e) => setStatus(e.target.value)}
                  placeholder="draft"
                />
              </div>
            </div>
          </Section>
          {sopId && (
            <>
              {updateSop.error ? <div className="text-rose-700 text-sm">{updateSop.error.message}</div> : null}

              <div className="flex justify-end">
                <Button onClick={() => updateSop.mutate()} disabled={updateSop.isPending}>
                  Update SOP
                </Button>
              </div>
            </>
          )}

          {!sopId && (
            <>
              {uploadNewSop.error ? <div className="text-rose-700 text-sm">{uploadNewSop.error.message}</div> : null}

              <div className="flex justify-end">
                <Button onClick={() => uploadNewSop.mutate()} disabled={uploadNewSop.isPending}>
                  Upload SOP
                </Button>
              </div>
            </>
          )}
        </div>
      </Panel>
    </div>
  );
}
