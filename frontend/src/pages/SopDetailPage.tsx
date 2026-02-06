import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  downloadSopUrl,
  getSop,
  ingestSop,
  listSopIngestions,
  listSopRules,
  listSopSteps,
  updateSopRevision
} from "@/api/sops";
import { Button } from "@/ui/Button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/ui/Tabs";
import { useParams,Link } from "react-router-dom";
import { useMemo, useState } from "react";
import { PageHeader } from "@/components/PageHeader";
import { StatusStrip } from "@/components/StatusStrip";
import { StatusBadge } from "@/components/StatusBadge";
import { Meta } from "@/components/Meta";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";
import { EmptyState } from "@/components/EmptyState";
import { DataItem } from "@/components/DataItem";

function fmtDateTime(v?: string | null) {
  if (!v) return "—";
  try {
    return new Date(v).toLocaleString();
  } catch {
    return v;
  }
}

export default function SopDetailPage() {
  const { sopId } = useParams();
  if (!sopId) throw new Error("Missing sopId");

  const qc = useQueryClient();
  const [tab, setTab] = useState<"steps" | "rules" | "ingestions">("steps");

  const sop = useQuery({ queryKey: ["sop", sopId], queryFn: () => getSop(sopId) });
  const steps = useQuery({ queryKey: ["sopSteps", sopId], queryFn: () => listSopSteps(sopId) });
  const rules = useQuery({ queryKey: ["sopRules", sopId], queryFn: () => listSopRules(sopId) });
  const ingestions = useQuery({
    queryKey: ["sopIngestions", sopId],
    queryFn: () => listSopIngestions(sopId),
  });

  const ingest = useMutation({
    mutationFn: () => ingestSop(sopId),
    onSuccess: async () => {
      await Promise.all([
        qc.invalidateQueries({ queryKey: ["sopIngestions", sopId] }),
        qc.invalidateQueries({ queryKey: ["sopSteps", sopId] }),
        qc.invalidateQueries({ queryKey: ["sopRules", sopId] }),
      ]);
    },
  });

  const updateSop = useMutation({
    mutationFn: () => updateSopRevision(sopId),
    onSuccess: async () => {
      // await Promise.all([
      //   // qc.invalidateQueries({ queryKey: ["sopIngestions", sopId] }),
      //   // qc.invalidateQueries({ queryKey: ["sopSteps", sopId] }),
      //   // qc.invalidateQueries({ queryKey: ["sopRules", sopId] }),
      // ]);
    },
  });

  const headerTitle = sop.data?.code ?? "SOP";
  const headerSub = sop.data?.title ?? sopId;

  const hasSteps = (steps.data?.length ?? 0) > 0;
  const hasRules = (rules.data?.length ?? 0) > 0;
  const hasIngestions = (ingestions.data?.length ?? 0) > 0;

  const busy = sop.isLoading || steps.isLoading || rules.isLoading || ingestions.isLoading;

  const errMsg = useMemo(() => {
    const e = sop.error || steps.error || rules.error || ingestions.error || ingest.error;
    return e ? (e as any).message ?? String(e) : null;
  }, [sop.error, steps.error, rules.error, ingestions.error, ingest.error]);

  return (
    <div>
      <PageHeader
        title={headerTitle}
        subtitle={headerSub}
        right={
          <>
            <Link className="link font-medium" to={`/sops/update/${sopId}`}>
               Update SOP
            </Link>
            {/* <Button
              variant="secondary"
              onClick={() => window.open(downloadSopUrl(sopId), "_blank")}
              type="button"
            >
              Download PDF
            </Button> */}
            <Button onClick={() => ingest.mutate()} disabled={ingest.isPending} type="button">
              Ingest (AI Draft)
            </Button>
            <Button onClick={() => ingest.mutate()}  type="button">
              Submit SOP
            </Button>
          </>
        }
      />

      <StatusStrip>
        <StatusBadge status={sop.data?.status ?? "draft"} />
        <Meta label="Version" value={sop.data?.version ?? "—"} />
        <Meta label="Effective" value={sop.data?.effective_date ?? "—"} />
        <Meta label="SOP ID" value={<span className="text-xs text-neutral-500">{sopId}</span>} />
      </StatusStrip>

      {busy ? <div className="text-sm text-neutral-600">Loading…</div> : null}
      {errMsg ? <div className="text-sm text-rose-700">{errMsg}</div> : null}

      <Panel className="space-y-4">
        <Section
          title="Approved content"
          subtitle="Approved steps/rules are immutable. Draft review + approval will be added next."
        >
          <Tabs defaultValue="steps">
            <TabsList>
              <TabsTrigger active={tab === "steps"} onClick={() => setTab("steps")}>
                Steps
              </TabsTrigger>
              <TabsTrigger active={tab === "rules"} onClick={() => setTab("rules")}>
                Rules
              </TabsTrigger>
              <TabsTrigger active={tab === "ingestions"} onClick={() => setTab("ingestions")}>
                Ingestions
              </TabsTrigger>
            </TabsList>

            <TabsContent active={tab === "steps"}>
              {hasSteps ? (
                <div className="space-y-2">
                  {(steps.data ?? []).map((st: any, i: number) => (
                    <DataItem
                      key={st.id ?? i}
                      title={st.title ?? `Step ${i + 1}`}
                      subtitle={st.text ? <span className="whitespace-pre-wrap">{st.text}</span> : null}
                    />
                  ))}
                </div>
              ) : (
                <EmptyState
                  title="No approved steps yet"
                  description="Run ingestion to generate a draft. After QA approval, immutable steps will appear here."
                />
              )}
            </TabsContent>

            <TabsContent active={tab === "rules"}>
              {hasRules ? (
                <div className="space-y-2">
                  {(rules.data ?? []).map((r: any, i: number) => (
                    <DataItem
                      key={r.id ?? i}
                      title={r.rule_text ?? `Rule ${i + 1}`}
                      subtitle={
                        r.confidence != null ? (
                          <>Confidence: <span className="font-medium">{String(r.confidence)}</span></>
                        ) : (
                          "—"
                        )
                      }
                    />
                  ))}
                </div>
              ) : (
                <EmptyState
                  title="No approved rules yet"
                  description="After QA approval, immutable compliance rules will appear here."
                />
              )}
            </TabsContent>

            <TabsContent active={tab === "ingestions"}>
              {hasIngestions ? (
                <div className="space-y-2">
                  {(ingestions.data ?? []).map((ing: any) => (
                    <DataItem
                      key={ing.id}
                      title={<span className="text-sm font-medium">Ingestion: <span className="text-neutral-700">{ing.id}</span></span>}
                      subtitle={
                        <>
                          <div>{fmtDateTime(ing.created_at)}</div>
                          {ing.bytes_sha256 ? <div className="mt-0.5">SHA256: {ing.bytes_sha256}</div> : null}
                        </>
                      }
                      right={<StatusBadge status={ing.status ?? "open"} />}
                    />
                  ))}
                </div>
              ) : (
                <EmptyState
                  title="No ingestions yet"
                  description="Click “Ingest (AI Draft)” to create an ingestion and draft output."
                />
              )}
            </TabsContent>
          </Tabs>
        </Section>
      </Panel>
    </div>
  );
}
