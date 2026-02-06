import { PageHeader } from "@/components/PageHeader";
import { Panel } from "@/components/Panel";
import { Section } from "@/components/Section";

export default function UsersPage() {
  return (
    <div>
      <PageHeader title="Users & Roles" subtitle="Create users and assign roles (admin/qa/supervisor/operator)." />
      <Panel>
        <Section title="Coming soon">
          <div className="text-sm text-neutral-600">This module will be integrated into the master QMS flow.</div>
        </Section>
      </Panel>
    </div>
  );
}
