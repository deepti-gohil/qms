import { useQuery } from "@tanstack/react-query";
import { listSops } from "@/api/sops";
import { Button } from "@/ui/Button";
import { Link, useNavigate } from "react-router-dom";
import { PageHeader } from "@/components/PageHeader";
import { StatusBadge } from "@/components/StatusBadge";
import { Table, TBody, TD, TH, THead, TR } from "@/ui/Table";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";
import { EmptyState } from "@/components/EmptyState";

export default function SopListPage() {
  const nav = useNavigate();
  const q = useQuery({ queryKey: ["sops"], queryFn: () => listSops(100, 0) });

  const has = (q.data?.length ?? 0) > 0;

  return (
    <div>
      <PageHeader
        title="SOPs"
        subtitle="Document control: upload, ingest, approve, execute."
        right={<Button onClick={() => nav("/sops/upload")}>Upload SOP</Button>}
      />

      <Panel className="space-y-4">
        <Section
          title="SOP library"
          subtitle="Use SOP code/title to locate procedures. Detailed version control will be added with revisions."
        >
          {q.isLoading ? <div className="text-sm text-neutral-600">Loading…</div> : null}
          {q.error ? <div className="text-sm text-rose-700">{q.error.message}</div> : null}

          {!q.isLoading && !has ? (
            <EmptyState title="No SOPs yet" description="Upload an SOP PDF to get started." />
          ) : null}

          {has ? (
            <div className="overflow-auto rounded-2xl border border-neutral-200">
              <Table>
                <THead>
                  <TR>
                    <TH style={{ minWidth: 220 }}>SOP</TH>
                    <TH style={{ minWidth: 120 }}>Status</TH>
                    <TH style={{ minWidth: 140 }}>Version</TH>
                    <TH style={{ minWidth: 160 }}>Effective Date</TH>
                    <TH style={{ minWidth: 220 }}>ID</TH>
                    <TH style={{ minWidth: 220 }}></TH>
                  </TR>
                </THead>

                <TBody>
                  {(q.data ?? []).map((s) => (
                    <TR key={s.id}>
                      <TD>
                        <div className="space-y-0.5">
                          <Link className="link font-medium" to={`${s.id}/revisions`}>
                            {s.code ?? "—"}
                          </Link>
                          <div className="text-xs text-neutral-500 truncate">
                            {s.title ?? "Untitled SOP"}
                          </div>
                        </div>
                      </TD>
                      <TD>
                        <StatusBadge status={s.status ?? "draft"} />
                      </TD>
                      <TD>
                        <div className="text-sm text-neutral-700">{s.version ?? "—"}</div>
                      </TD>
                      <TD>
                        <div className="text-sm text-neutral-700">{s.effective_date ?? "—"}</div>
                      </TD>
                      <TD>
                        <div className="text-xs text-neutral-500">{s.id}</div>
                      </TD>
                      <TD>
                        <div className="text-xs text-neutral-500">
                          <Link className="link font-medium" to={`${s.id}/revisions`}>
                            Show All
                          </Link>
                        </div>
                      </TD>
                    </TR>
                  ))}
                </TBody>
              </Table>
            </div>
          ) : null}
        </Section>
      </Panel>
    </div>
  );
}
