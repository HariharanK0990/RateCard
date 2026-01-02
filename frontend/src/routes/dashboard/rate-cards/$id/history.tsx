import { createFileRoute, redirect, Link } from "@tanstack/react-router";
import { AppLayout } from "@/components/layout/AppLayout";
import { Button } from "@/components/ui/button";
import { VersionHistory } from "@/components/rate-card/VersionHistory";
import { useRateCardVersions } from "@/hooks/useRateCards";
import { ArrowLeft } from "lucide-react";

export const Route = createFileRoute("/dashboard/rate-cards/$id/history")({
  beforeLoad: () => {
    const stored = localStorage.getItem("ratecard_auth");
    if (!stored) {
      throw redirect({ to: "/login" });
    }
  },
  component: RateCardHistoryPage,
});

function RateCardHistoryPage() {
  const { id } = Route.useParams();
  const { data, isLoading, error } = useRateCardVersions(id);

  if (isLoading) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-gray-500">Loading...</div>
      </AppLayout>
    );
  }

  if (error || !data) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-red-500">
          Error loading version history: {error?.message || "Not found"}
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="icon" asChild>
            <Link to="/dashboard/rate-cards/$id" params={{ id }}>
              <ArrowLeft className="h-4 w-4" />
            </Link>
          </Button>
          <div>
            <h1 className="text-2xl font-bold">{data.rate_card.name}</h1>
            <p className="text-gray-500">
              Version History ({data.total_versions} versions)
            </p>
          </div>
        </div>

        <VersionHistory versions={data.versions} />
      </div>
    </AppLayout>
  );
}
