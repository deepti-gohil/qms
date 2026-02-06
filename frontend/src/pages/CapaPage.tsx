import { PageHeader } from "@/components/PageHeader";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";

export default function CapaPage() {
  return (
    <div>
      <PageHeader title="CAPA" subtitle="Root cause → actions → effectiveness → closure." />
      <Panel>
        <Section title="Coming soon">
          <div className="text-sm text-neutral-600">This module will be integrated into the master QMS flow.</div>
        </Section>
      </Panel>
    </div>
  );
}
