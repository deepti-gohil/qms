import { PageHeader } from "@/components/PageHeader";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";

export default function AuditTrailPage() {
  return (
    <div>
      <PageHeader title="Audit Trail" subtitle="Searchable system-wide event log." />
      <Panel>
        <Section title="Coming soon">
          <div className="text-sm text-neutral-600">This module will be integrated into the master QMS flow.</div>
        </Section>
      </Panel>
    </div>
  );
}
