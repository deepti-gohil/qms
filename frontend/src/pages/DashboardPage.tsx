import { PageHeader } from "@/components/PageHeader";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";

export default function DashboardPage() {
  return (
    <div>
      <PageHeader title="Dashboard" subtitle="Today’s work queue (approvals, investigations, overdue actions)." />

      <Panel>
        <div className="space-y-3">
          <Section title="My tasks">
            <div className="text-sm text-neutral-600">Coming soon: drafts pending review, deviations to triage, CAPA actions due.</div>
          </Section>
        </div>
      </Panel>
    </div>
  );
}
