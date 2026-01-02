import { createFileRoute, redirect, Link, useNavigate } from "@tanstack/react-router";
import { AppLayout } from "@/components/layout/AppLayout";
import { Button } from "@/components/ui/button";
import { RateCardForm, type RateCardFormValues } from "@/components/rate-card/RateCardForm";
import { useRateCard, useCreateRateCard } from "@/hooks/useRateCards";
import { ArrowLeft } from "lucide-react";
import type { RateCardVersion } from "@/types";

export const Route = createFileRoute("/dashboard/rate-cards/clone/$id")({
  beforeLoad: () => {
    const stored = localStorage.getItem("ratecard_auth");
    if (!stored) {
      throw redirect({ to: "/login" });
    }
    const auth = JSON.parse(stored);
    if (auth.role !== "crm") {
      throw redirect({ to: "/dashboard" });
    }
  },
  component: CloneRateCardPage,
});

function getLatestVersion(versions: RateCardVersion[] | undefined): RateCardVersion | null {
  if (!versions || versions.length === 0) return null;
  return versions.reduce((latest, v) => (v.version > latest.version ? v : latest), versions[0]);
}

function CloneRateCardPage() {
  const { id } = Route.useParams();
  const navigate = useNavigate();
  const { data: sourceRateCard, isLoading, error } = useRateCard(id);
  const createMutation = useCreateRateCard();

  if (isLoading) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-gray-500">Loading...</div>
      </AppLayout>
    );
  }

  if (error || !sourceRateCard) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-red-500">
          Error loading rate card: {error?.message || "Not found"}
        </div>
      </AppLayout>
    );
  }

  const latestVersion = getLatestVersion(sourceRateCard.versions);

  if (!latestVersion) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-red-500">No version found</div>
      </AppLayout>
    );
  }

  const handleSaveDraft = async (values: RateCardFormValues) => {
    const result = await createMutation.mutateAsync({
      name: values.name,
      code_type: values.code_type,
      code: values.code,
      currency: values.currency,
      pricing_model: values.pricing_model,
      pricing_config: values.pricing_config,
      description: values.description,
    });
    // Navigate to edit page of newly created rate card
    navigate({ to: "/dashboard/rate-cards/$id/edit", params: { id: result.id } });
  };

  const handleSendForApproval = async (values: RateCardFormValues, approverId: string) => {
    await createMutation.mutateAsync({
      name: values.name,
      code_type: values.code_type,
      code: values.code,
      currency: values.currency,
      pricing_model: values.pricing_model,
      pricing_config: values.pricing_config,
      description: values.description,
      submitted_to: approverId,
    });
    navigate({ to: "/dashboard" });
  };

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="icon" asChild>
            <Link to="/dashboard">
              <ArrowLeft className="h-4 w-4" />
            </Link>
          </Button>
          <div>
            <h1 className="text-2xl font-bold">Clone Rate Card</h1>
            <p className="text-gray-500">Based on: {sourceRateCard.name}</p>
          </div>
        </div>

        <RateCardForm
          mode="clone"
          defaultValues={{
            name: "", // Clear name for clone
            code_type: latestVersion.code_type,
            code: latestVersion.code,
            currency: latestVersion.currency,
            description: latestVersion.description || "",
            pricing_model: latestVersion.pricing_model,
            pricing_config: latestVersion.pricing_config,
          }}
          onSaveDraft={handleSaveDraft}
          onSendForApproval={handleSendForApproval}
          isLoading={createMutation.isPending}
        />
      </div>
    </AppLayout>
  );
}
