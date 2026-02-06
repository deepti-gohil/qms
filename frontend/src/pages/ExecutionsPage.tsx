import { PageHeader } from "@/components/PageHeader";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";

export default function ExecutionsPage() {
  return (
    <div>
      <PageHeader title="Executions" subtitle="Run SOP checklists and capture controlled records." />
      <Panel>
        <Section title="Coming soon">
          <div className="text-sm text-neutral-600">This module will be integrated into the master QMS flow.</div>
        </Section>
      </Panel>
    </div>
  );
}
