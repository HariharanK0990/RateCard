import { createFileRoute, redirect, Link, useNavigate } from "@tanstack/react-router";
import { AppLayout } from "@/components/layout/AppLayout";
import { Button } from "@/components/ui/button";
import { RateCardForm, type RateCardFormValues } from "@/components/rate-card/RateCardForm";
import { useCreateRateCard } from "@/hooks/useRateCards";
import { ArrowLeft } from "lucide-react";

export const Route = createFileRoute("/dashboard/rate-cards/new")({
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
  component: NewRateCardPage,
});

function NewRateCardPage() {
  const navigate = useNavigate();
  const createMutation = useCreateRateCard();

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
          <h1 className="text-2xl font-bold">Create New Rate Card</h1>
        </div>

        <RateCardForm
          mode="create"
          onSaveDraft={handleSaveDraft}
          onSendForApproval={handleSendForApproval}
          isLoading={createMutation.isPending}
        />
      </div>
    </AppLayout>
  );
}
