import { PageHeader } from "@/components/PageHeader";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";

export default function ChangeControlPage() {
  return (
    <div>
      <PageHeader title="Change Control" subtitle="Controlled changes to SOP/process/equipment." />
      <Panel>
        <Section title="Coming soon">
          <div className="text-sm text-neutral-600">This module will be integrated into the master QMS flow.</div>
        </Section>
      </Panel>
    </div>
  );
}
