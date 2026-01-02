import { createFileRoute, redirect } from "@tanstack/react-router";
import { AppLayout } from "@/components/layout/AppLayout";
import { RateCardTable } from "@/components/rate-card/RateCardTable";
import { ApprovalQueue } from "@/components/rate-card/ApprovalQueue";
import { useAuth } from "@/hooks/useAuth";

export const Route = createFileRoute("/dashboard/")({
  beforeLoad: () => {
    const stored = localStorage.getItem("ratecard_auth");
    if (!stored) {
      throw redirect({ to: "/login" });
    }
  },
  component: DashboardPage,
});

function DashboardPage() {
  const { canApprove } = useAuth();

  return (
    <AppLayout>
      <div className="space-y-8">
        {canApprove && (
          <section>
            <h2 className="text-lg font-semibold mb-4">Pending Approvals</h2>
            <ApprovalQueue />
          </section>
        )}

        <section>
          <h2 className="text-lg font-semibold mb-4">Rate Cards</h2>
          <RateCardTable />
        </section>
      </div>
    </AppLayout>
  );
}
