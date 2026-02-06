import { useMutation, useQuery } from "@tanstack/react-query";
import { listSopRevisions, getSop, updateSopRevision } from "@/api/sops";
import { Button } from "@/ui/Button";
import { Link, useNavigate, useParams } from "react-router-dom";
import { PageHeader } from "@/components/PageHeader";
import { StatusBadge } from "@/components/StatusBadge";
import { StatusStrip } from "@/components/StatusStrip";
import { Meta } from "@/components/Meta";
import { Table, TBody, TD, TH, THead, TR, TableWrap } from "@/ui/Table";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";
import { EmptyState } from "@/components/EmptyState";

export default function SopRevisionListPage() {
  const { sopId } = useParams();
  if (!sopId) throw new Error("Missing sopId");
  const nav = useNavigate();
  const sop = useQuery({ queryKey: ["sop", sopId], queryFn: () => getSop(sopId) });
  const q = useQuery({ queryKey: ["listSopRevisions"], queryFn: () => listSopRevisions(sopId, 100, 0) });

  const has = (q.data?.length ?? 0) > 0;

  const headerTitle = sop.data?.code ?? "SOP";
  const headerSub = sop.data?.title ?? sopId;

  const createNewRevision = useMutation({
    mutationFn: () => true,
    onSuccess: async () => {
      // await Promise.all([
      //   // qc.invalidateQueries({ queryKey: ["sopIngestions", sopId] }),
      //   // qc.invalidateQueries({ queryKey: ["sopSteps", sopId] }),
      //   // qc.invalidateQueries({ queryKey: ["sopRules", sopId] }),
      // ]);
    },
  });

  return (
    <div>
      <PageHeader
        title={`${headerTitle} Revisions`}
        subtitle="Document Revisions: view and verify."
        right={
          <>
            <Button onClick={() => createNewRevision.mutate()} type="button">
              New Revision
            </Button>
            {sop.data?.status == "draft" && <Link className="link font-medium" to={`/sops/update/${sopId}`}>
              Edit SOP
            </Link>}
          </>

        }

      />

      <StatusStrip>
        <StatusBadge status={sop.data?.status ?? "draft"} />
        <Meta label="Code" value={sop.data?.code ?? "—"} />
        <Meta label="Version" value={sop.data?.version ?? "—"} />
        <Meta label="Effective" value={sop.data?.effective_date ?? "—"} />
        <Meta label="SOP ID" value={<span className="text-xs text-neutral-500">{sopId}</span>} />
      </StatusStrip>

      <Panel className="space-y-4">
        <Section
          title="SOP Revisions"
          subtitle="Use SOP code/title to locate procedures. Detailed version control will be added with revisions."
        >
          {q.isLoading ? <div className="text-sm text-neutral-600">Loading…</div> : null}
          {q.error ? <div className="text-sm text-rose-700">{q.error.message}</div> : null}

          {!q.isLoading && !has ? (
            <EmptyState title="No SOP Revisions found yet" description="" />
          ) : null}

          {has ? (
            <div className="overflow-auto rounded-2xl border border-neutral-200">
              <TableWrap>
                <Table>
                  <THead>
                    <TR>
                      <TH style={{ minWidth: 120 }}>Status</TH>
                      <TH style={{ minWidth: 140 }}>Version</TH>
                      <TH style={{ minWidth: 160 }}>Effective Date</TH>
                      <TH style={{ minWidth: 220 }}>Created at</TH>
                      <TH style={{ minWidth: 220 }}>Evidence File</TH>
                      <TH style={{ minWidth: 220 }}>Ingestion Status</TH>
                      <TH style={{ minWidth: 220 }}>Ingestion Id</TH>
                      <TH style={{ minWidth: 220 }}></TH>
                    </TR>
                  </THead>

                  <TBody>
                    {(q.data ?? []).map((s) => (
                      <TR key={s.id}>

                        <TD>
                          <Link className="link font-medium" to={`/sops/${sopId}`}>
                            {s.status}
                          </Link>
                          <StatusBadge status={s.status} />
                        </TD>
                        <TD>
                          <div className="text-sm text-neutral-700">{s.rev_code}</div>
                        </TD>
                        <TD>
                          <div className="text-sm text-neutral-700">{s.effective_date}</div>
                        </TD>
                        <TD>
                          <div className="text-xs text-neutral-500">{s.created_at}</div>
                        </TD>
                        <TD>
                          <div className="text-xs text-neutral-500">{s.evidence_file_id}</div>
                        </TD>
                        <TD>
                          <div className="text-xs text-neutral-500">{s.latest_ingestion_status}</div>
                        </TD>
                        <TD>
                          <div className="text-xs text-neutral-500">{s.latest_ingestion_id}</div>
                        </TD>
                      </TR>
                    ))}
                  </TBody>
                </Table>
              </TableWrap>
            </div>
          ) : null}
        </Section>
      </Panel>
    </div>
  );
}
