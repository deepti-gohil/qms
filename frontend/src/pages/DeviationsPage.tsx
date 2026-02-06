import { PageHeader } from "@/components/PageHeader";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";

export default function DeviationsPage() {
  return (
    <div>
      <PageHeader title="Deviations" subtitle="Triage → investigation → approval → close." />
      <Panel>
        <Section title="Coming soon">
          <div className="text-sm text-neutral-600">This module will be integrated into the master QMS flow.</div>
        </Section>
      </Panel>
    </div>
  );
}
