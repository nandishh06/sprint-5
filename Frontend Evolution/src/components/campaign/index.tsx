import { SectionCard } from "@/components/shared/SectionCard";
import { Badge } from "@/components/ui/badge";
export function CampaignCard() {
  return <SectionCard title="Campaign" description="Draft or live campaign." />;
}
export function CampaignStatusCard() {
  return <SectionCard title="Meta Status" description="Connection and account health." />;
}
export function CampaignHealthCard() {
  return <SectionCard title="Campaign Health" description="Performance signals." />;
}
export function PlatformBadge({ platform }: { platform: string }) {
  return <Badge variant="secondary">{platform}</Badge>;
}
