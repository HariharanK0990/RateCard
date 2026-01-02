import { useState } from "react";
import { createFileRoute, redirect, Link, useNavigate } from "@tanstack/react-router";
import { AppLayout } from "@/components/layout/AppLayout";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { useRateCard, useChangeStatus, useCreateDraft } from "@/hooks/useRateCards";
import { useAuth } from "@/hooks/useAuth";
import type { VersionStatus, PerAssetPricing, PerSeatPricing } from "@/types";
import { ArrowLeft, Pencil, Plus, X, Check, History } from "lucide-react";

const STATUS_LABELS: Record<VersionStatus, string> = {
  draft: "Draft",
  pending_approval: "Pending Approval",
  approved: "Approved",
  rejected: "Rejected",
};

const STATUS_VARIANTS: Record<VersionStatus, "default" | "secondary" | "destructive" | "outline"> = {
  draft: "secondary",
  pending_approval: "default",
  approved: "outline",
  rejected: "destructive",
};

export const Route = createFileRoute("/dashboard/rate-cards/$id/")({
  beforeLoad: () => {
    const stored = localStorage.getItem("ratecard_auth");
    if (!stored) {
      throw redirect({ to: "/login" });
    }
  },
  component: RateCardDetailPage,
});

function RateCardDetailPage() {
  const { id } = Route.useParams();
  const navigate = useNavigate();
  const { canEdit, canApprove } = useAuth();
  const { data: rateCard, isLoading, error } = useRateCard(id);

  const [showRejectDialog, setShowRejectDialog] = useState(false);
  const [rejectionReason, setRejectionReason] = useState("");

  const changeStatusMutation = useChangeStatus(
    rateCard?.versions?.[0]?.id || ""
  );
  const createDraftMutation = useCreateDraft(id);

  if (isLoading) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-gray-500">Loading...</div>
      </AppLayout>
    );
  }

  if (error || !rateCard) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-red-500">
          Error loading rate card: {error?.message || "Not found"}
        </div>
      </AppLayout>
    );
  }

  const latestVersion = rateCard.versions?.reduce(
    (latest, v) => (v.version > latest.version ? v : latest),
    rateCard.versions[0]
  );

  if (!latestVersion) {
    return (
      <AppLayout>
        <div className="text-center py-8 text-red-500">No version found</div>
      </AppLayout>
    );
  }

  const handleApprove = async () => {
    try {
      await changeStatusMutation.mutateAsync({
        draft_version: latestVersion.draft_version,
        status: "approved",
      });
      navigate({ to: "/dashboard" });
    } catch (err) {
      console.error("Failed to approve:", err);
    }
  };

  const handleReject = async () => {
    if (!rejectionReason.trim()) return;
    try {
      await changeStatusMutation.mutateAsync({
        draft_version: latestVersion.draft_version,
        status: "rejected",
        rejection_reason: rejectionReason,
      });
      setShowRejectDialog(false);
      navigate({ to: "/dashboard" });
    } catch (err) {
      console.error("Failed to reject:", err);
    }
  };

  const handleWithdraw = async () => {
    try {
      await changeStatusMutation.mutateAsync({
        draft_version: latestVersion.draft_version,
        status: "draft",
      });
    } catch (err) {
      console.error("Failed to withdraw:", err);
    }
  };

  const handleCreateNewDraft = async () => {
    try {
      await createDraftMutation.mutateAsync({});
      navigate({
        to: "/dashboard/rate-cards/$id/edit",
        params: { id },
      });
    } catch (err) {
      console.error("Failed to create draft:", err);
    }
  };

  const isEditable =
    latestVersion.status === "draft" || latestVersion.status === "rejected";
  const isPending = latestVersion.status === "pending_approval";
  const isApproved = latestVersion.status === "approved";

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="icon" asChild>
              <Link to="/dashboard">
                <ArrowLeft className="h-4 w-4" />
              </Link>
            </Button>
            <div>
              <h1 className="text-2xl font-bold">{rateCard.name}</h1>
              <p className="text-gray-500">Version {latestVersion.version}</p>
            </div>
            <Badge variant={STATUS_VARIANTS[latestVersion.status]}>
              {STATUS_LABELS[latestVersion.status]}
            </Badge>
          </div>

          <div className="flex items-center gap-2">
            <Button variant="outline" asChild>
              <Link to="/dashboard/rate-cards/$id/history" params={{ id }}>
                <History className="h-4 w-4 mr-2" />
                History
              </Link>
            </Button>

            {canEdit && isEditable && (
              <Button asChild>
                <Link to="/dashboard/rate-cards/$id/edit" params={{ id }}>
                  <Pencil className="h-4 w-4 mr-2" />
                  Edit
                </Link>
              </Button>
            )}

            {canEdit && isPending && (
              <Button variant="outline" onClick={handleWithdraw}>
                <X className="h-4 w-4 mr-2" />
                Withdraw
              </Button>
            )}

            {canEdit && isApproved && (
              <Button onClick={handleCreateNewDraft}>
                <Plus className="h-4 w-4 mr-2" />
                New Draft
              </Button>
            )}

            {canApprove && isPending && (
              <>
                <Button
                  variant="outline"
                  className="text-red-600"
                  onClick={() => setShowRejectDialog(true)}
                >
                  <X className="h-4 w-4 mr-2" />
                  Reject
                </Button>
                <Button onClick={handleApprove}>
                  <Check className="h-4 w-4 mr-2" />
                  Approve
                </Button>
              </>
            )}
          </div>
        </div>

        {latestVersion.rejection_reason && (
          <Card className="border-red-200 bg-red-50">
            <CardHeader>
              <CardTitle className="text-red-700">Rejection Reason</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-red-600">{latestVersion.rejection_reason}</p>
            </CardContent>
          </Card>
        )}

        <div className="grid grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle>Basic Information</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-500">Code Type</p>
                  <p className="font-medium uppercase">{latestVersion.code_type}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Code</p>
                  <p className="font-medium">{latestVersion.code}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Currency</p>
                  <p className="font-medium">{latestVersion.currency}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Pricing Model</p>
                  <p className="font-medium capitalize">
                    {latestVersion.pricing_model.replace("_", " ")}
                  </p>
                </div>
              </div>
              {latestVersion.description && (
                <div>
                  <p className="text-sm text-gray-500">Description</p>
                  <p>{latestVersion.description}</p>
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Pricing Configuration</CardTitle>
            </CardHeader>
            <CardContent>
              <PricingDetails
                model={latestVersion.pricing_model}
                config={latestVersion.pricing_config}
              />
            </CardContent>
          </Card>
        </div>
      </div>

      <Dialog open={showRejectDialog} onOpenChange={setShowRejectDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Reject Rate Card</DialogTitle>
            <DialogDescription>
              Please provide a reason for rejecting this rate card.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-2">
            <Label htmlFor="reason">Rejection Reason</Label>
            <Textarea
              id="reason"
              value={rejectionReason}
              onChange={(e) => setRejectionReason(e.target.value)}
              placeholder="Enter reason..."
              rows={4}
            />
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowRejectDialog(false)}>
              Cancel
            </Button>
            <Button
              variant="destructive"
              onClick={handleReject}
              disabled={!rejectionReason.trim()}
            >
              Reject
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </AppLayout>
  );
}

function PricingDetails({
  model,
  config,
}: {
  model: string;
  config: PerAssetPricing | PerSeatPricing;
}) {
  if (model === "per_asset") {
    const perAsset = config as PerAssetPricing;
    return (
      <div className="space-y-4">
        <div>
          <p className="text-sm text-gray-500">Pricing Type</p>
          <p className="font-medium capitalize">{perAsset.pricing_type}</p>
        </div>
        {perAsset.pricing_type === "flat" && perAsset.flat_rate && (
          <div>
            <p className="text-sm text-gray-500">Flat Rate</p>
            <p className="font-medium">{perAsset.flat_rate}</p>
          </div>
        )}
        {perAsset.pricing_type === "tiered" && perAsset.tiers && (
          <div>
            <p className="text-sm text-gray-500 mb-2">Tiers</p>
            <div className="border rounded">
              <table className="w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-3 py-2 text-left">From</th>
                    <th className="px-3 py-2 text-left">To</th>
                    <th className="px-3 py-2 text-left">Rate</th>
                  </tr>
                </thead>
                <tbody>
                  {perAsset.tiers.map((tier, i) => (
                    <tr key={i} className="border-t">
                      <td className="px-3 py-2">{tier.from_units}</td>
                      <td className="px-3 py-2">{tier.to_units ?? "∞"}</td>
                      <td className="px-3 py-2">{tier.rate}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
        {perAsset.rework_rate && (
          <div>
            <p className="text-sm text-gray-500">Rework Rate</p>
            <p className="font-medium">{perAsset.rework_rate}</p>
          </div>
        )}
        {perAsset.surge_pricing?.enabled && (
          <div>
            <p className="text-sm text-gray-500">Surge Pricing</p>
            <p className="font-medium">
              {perAsset.surge_pricing.surge_rate} after{" "}
              {perAsset.surge_pricing.threshold_units} units (
              {perAsset.surge_pricing.frequency})
            </p>
          </div>
        )}
      </div>
    );
  }

  const perSeat = config as PerSeatPricing;
  return (
    <div>
      <p className="text-sm text-gray-500 mb-2">Seats</p>
      <div className="border rounded">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-3 py-2 text-left">Role</th>
              <th className="px-3 py-2 text-left">Seats</th>
              <th className="px-3 py-2 text-left">Type</th>
              <th className="px-3 py-2 text-left">Rate</th>
            </tr>
          </thead>
          <tbody>
            {perSeat.seats?.map((seat, i) => (
              <tr key={i} className="border-t">
                <td className="px-3 py-2 capitalize">
                  {seat.role === "other" ? seat.role_other : seat.role}
                </td>
                <td className="px-3 py-2">{seat.seats}</td>
                <td className="px-3 py-2 capitalize">{seat.seat_type}</td>
                <td className="px-3 py-2">
                  {seat.rate} / {seat.rate_period.replace("per_", "")}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
