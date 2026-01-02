import { createFileRoute, redirect, Link, useNavigate } from "@tanstack/react-router";
import { AppLayout } from "@/components/layout/AppLayout";
import { Button } from "@/components/ui/button";
import { RateCardForm, type RateCardFormValues } from "@/components/rate-card/RateCardForm";
import { useRateCard, useUpdateDraft, useChangeStatus } from "@/hooks/useRateCards";
import { ArrowLeft } from "lucide-react";
import type { RateCardVersion } from "@/types";

export const Route = createFileRoute("/dashboard/rate-cards/$id/edit")({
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
  component: EditRateCardPage,
});

function getLatestVersion(versions: RateCardVersion[] | undefined): RateCardVersion | null {
  if (!versions || versions.length === 0) return null;
  return versions.reduce((latest, v) => (v.version > latest.version ? v : latest), versions[0]);
}

function EditRateCardPage() {
  const { id } = Route.useParams();
  const navigate = useNavigate();
  const { data: rateCard, isLoading, error } = useRateCard(id);

  const latestVersion = getLatestVersion(rateCard?.versions);
  const updateMutation = useUpdateDraft(latestVersion?.id || "");
  const changeStatusMutation = useChangeStatus(latestVersion?.id || "");

  if (isLoading) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-gray-500">Loading...</div>
      </AppLayout>
    );
  }

  if (error || !rateCard || !latestVersion) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-red-500">
          Error loading rate card: {error?.message || "Not found"}
        </div>
      </AppLayout>
    );
  }

  const isEditable =
    latestVersion.status === "draft" || latestVersion.status === "rejected";

  if (!isEditable) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-red-500">
          This rate card cannot be edited in its current status.
        </div>
      </AppLayout>
    );
  }

  const handleSaveDraft = async (values: RateCardFormValues) => {
    await updateMutation.mutateAsync({
      draft_version: latestVersion.draft_version,
      code_type: values.code_type,
      code: values.code,
      currency: values.currency,
      pricing_model: values.pricing_model,
      pricing_config: values.pricing_config,
      description: values.description,
    });
    // Stay on page - form will reset after save
  };

  const handleSendForApproval = async (values: RateCardFormValues, approverId: string) => {
    // First save any pending changes
    await updateMutation.mutateAsync({
      draft_version: latestVersion.draft_version,
      code_type: values.code_type,
      code: values.code,
      currency: values.currency,
      pricing_model: values.pricing_model,
      pricing_config: values.pricing_config,
      description: values.description,
    });

    // Then submit for approval
    await changeStatusMutation.mutateAsync({
      draft_version: latestVersion.draft_version + 1,
      status: "pending_approval",
      submitted_to: approverId,
    });

    navigate({ to: "/dashboard" });
  };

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
            <h1 className="text-2xl font-bold">Edit {rateCard.name}</h1>
            <p className="text-gray-500">Version {latestVersion.version}</p>
          </div>
        </div>

        <RateCardForm
          mode="edit"
          defaultValues={{
            name: rateCard.name,
            code_type: latestVersion.code_type,
            code: latestVersion.code,
            currency: latestVersion.currency,
            description: latestVersion.description || "",
            pricing_model: latestVersion.pricing_model,
            pricing_config: latestVersion.pricing_config,
          }}
          onSaveDraft={handleSaveDraft}
          onSendForApproval={handleSendForApproval}
          isLoading={updateMutation.isPending || changeStatusMutation.isPending}
        />
      </div>
    </AppLayout>
  );
}
