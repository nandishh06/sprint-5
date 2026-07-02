import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { MissionControlLayout } from "@/components/layouts/MissionControlLayout";
import { AmbientBackdrop, Card, PageHeader, StatusChip } from "@/components/mission/primitives";
import { MetaLogo, GoogleLogo } from "@/components/brand/BrandLogos";
import { Briefcase, Users, CreditCard, Plug, Shield, Check } from "lucide-react";
import type { ReactNode } from "react";

export const Route = createFileRoute("/settings")({
  head: () => ({ meta: [{ title: "Settings — Adora" }] }),
  component: SettingsPage,
});

const TABS = [
  { id: "workspace",    label: "Workspace",    icon: Briefcase },
  { id: "team",         label: "Team",         icon: Users },
  { id: "billing",      label: "Billing",      icon: CreditCard },
  { id: "integrations", label: "Integrations", icon: Plug },
  { id: "security",     label: "Security",     icon: Shield },
] as const;

type TabId = (typeof TABS)[number]["id"];

function SettingsPage() {
  const [tab, setTab] = useState<TabId>("workspace");

  return (
    <MissionControlLayout title="Settings">
      <div className="relative mx-auto max-w-5xl">
        <AmbientBackdrop />

        <PageHeader
          eyebrow="Settings"
          title={<span className="text-gradient-soft">Workspace &amp; integrations</span>}
          subtitle="Manage your workspace, team, billing, integrations and security."
        />

        <div className="grid gap-8 lg:grid-cols-[220px_1fr]">
          <nav className="flex flex-row gap-2 overflow-x-auto lg:flex-col">
            {TABS.map((t) => {
              const Icon = t.icon;
              const active = tab === t.id;
              return (
                <button
                  key={t.id}
                  onClick={() => setTab(t.id)}
                  className={`inline-flex items-center gap-2.5 rounded-lg border px-3.5 py-2 text-sm transition-colors ${
                    active
                      ? "border-white/15 bg-white/[0.06] text-foreground"
                      : "border-transparent text-foreground/60 hover:bg-white/[0.03] hover:text-foreground/90"
                  }`}
                >
                  <Icon className="h-4 w-4" /> {t.label}
                </button>
              );
            })}
          </nav>

          <div>
            {tab === "workspace" && <WorkspacePanel />}
            {tab === "team" && <TeamPanel />}
            {tab === "billing" && <BillingPanel />}
            {tab === "integrations" && <IntegrationsPanel />}
            {tab === "security" && <SecurityPanel />}
          </div>
        </div>
      </div>
    </MissionControlLayout>
  );
}

function Panel({ title, description, children }: { title: string; description?: string; children: ReactNode }) {
  return (
    <Card>
      <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/45">{title}</div>
      {description && <p className="mt-2 text-sm text-foreground/55">{description}</p>}
      <div className="mt-6 space-y-4">{children}</div>
    </Card>
  );
}

function Field({ label, value, placeholder }: { label: string; value?: string; placeholder?: string }) {
  return (
    <label className="block">
      <div className="mb-1.5 text-[11px] uppercase tracking-[0.18em] text-foreground/45">{label}</div>
      <input
        defaultValue={value}
        placeholder={placeholder}
        className="w-full rounded-lg border border-white/10 bg-white/[0.03] px-3.5 py-2.5 text-sm text-foreground placeholder:text-foreground/30 focus:border-primary/40 focus:outline-none"
      />
    </label>
  );
}

function WorkspacePanel() {
  return (
    <Panel title="Workspace" description="Basic info about your business, used across every campaign.">
      <Field label="Workspace name" value="Adora Skincare Co." />
      <Field label="Website" value="https://adoraskincare.co" />
      <Field label="Industry" value="D2C · Beauty & Personal Care" />
    </Panel>
  );
}

function TeamPanel() {
  const members = [
    { name: "Priya Rao",   email: "priya@brand.co",  role: "Owner" },
    { name: "Karan Mehta", email: "karan@brand.co",  role: "Marketer" },
  ];
  return (
    <Panel title="Team" description="Invite the people running growth with you.">
      <ul className="divide-y divide-white/5 rounded-xl border border-white/5">
        {members.map((m) => (
          <li key={m.email} className="flex items-center justify-between px-4 py-3">
            <div>
              <div className="text-sm font-medium">{m.name}</div>
              <div className="text-xs text-foreground/50">{m.email}</div>
            </div>
            <StatusChip label={m.role} tone={m.role === "Owner" ? "primary" : "muted"} />
          </li>
        ))}
      </ul>
      <button className="btn-lift inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/[0.03] px-4 py-2 text-sm hover:bg-white/[0.06]">
        Invite teammate
      </button>
    </Panel>
  );
}

function BillingPanel() {
  return (
    <Panel title="Billing" description="Your Adora subscription. Ad spend is billed by Meta and Google directly.">
      <div className="rounded-xl border border-white/10 bg-white/[0.03] p-5">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-sm text-foreground/60">Current plan</div>
            <div className="mt-1 text-xl font-medium">Growth · ₹4,999/month</div>
          </div>
          <StatusChip label="Active" tone="success" />
        </div>
      </div>
      <button className="btn-lift inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/[0.03] px-4 py-2 text-sm hover:bg-white/[0.06]">
        Manage plan
      </button>
    </Panel>
  );
}

function IntegrationsPanel() {
  return (
    <Panel title="Integrations" description="Connect the ad accounts Adora will manage.">
      <IntegrationRow
        logo={<MetaLogo className="h-3 w-auto" />}
        name="Meta Ads"
        detail="Business Manager · Adora Skincare"
        connected
      />
      <IntegrationRow
        logo={<GoogleLogo className="h-3.5 w-3.5" />}
        name="Google Ads"
        detail="Not yet connected"
      />
    </Panel>
  );
}

function IntegrationRow({
  logo,
  name,
  detail,
  connected,
}: {
  logo: ReactNode;
  name: string;
  detail: string;
  connected?: boolean;
}) {
  return (
    <div className="flex items-center justify-between rounded-xl border border-white/10 bg-white/[0.03] p-4">
      <div className="flex items-center gap-3">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-white/10 bg-white/[0.04]">
          {logo}
        </div>
        <div>
          <div className="text-sm font-medium">{name}</div>
          <div className="text-xs text-foreground/50">{detail}</div>
        </div>
      </div>
      {connected ? (
        <span className="inline-flex items-center gap-1.5 text-xs text-emerald-300">
          <Check className="h-3.5 w-3.5" /> Connected
        </span>
      ) : (
        <button className="rounded-full border border-white/15 bg-white/[0.03] px-3.5 py-1.5 text-xs hover:bg-white/[0.06]">
          Connect
        </button>
      )}
    </div>
  );
}

function SecurityPanel() {
  return (
    <Panel title="Security" description="Sign-in and account protection.">
      <Field label="Email" value="priya@brand.co" />
      <div className="flex items-center justify-between rounded-xl border border-white/10 bg-white/[0.03] p-4">
        <div>
          <div className="text-sm font-medium">Two-factor authentication</div>
          <div className="text-xs text-foreground/50">Add an extra layer of security to sign-in.</div>
        </div>
        <button className="rounded-full border border-white/15 bg-white/[0.03] px-3.5 py-1.5 text-xs hover:bg-white/[0.06]">
          Enable
        </button>
      </div>
    </Panel>
  );
}
