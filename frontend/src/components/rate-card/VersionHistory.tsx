import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import type { RateCardVersionWithUsers, VersionStatus } from "@/types";
import { Check, X, Clock, FileEdit } from "lucide-react";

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

const STATUS_ICONS: Record<VersionStatus, React.ReactNode> = {
  draft: <FileEdit className="h-4 w-4" />,
  pending_approval: <Clock className="h-4 w-4" />,
  approved: <Check className="h-4 w-4" />,
  rejected: <X className="h-4 w-4" />,
};

interface VersionHistoryProps {
  versions: RateCardVersionWithUsers[];
}

export function VersionHistory({ versions }: VersionHistoryProps) {
  if (versions.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">No version history</div>
    );
  }

  return (
    <div className="space-y-4">
      {versions.map((version, index) => (
        <Card
          key={version.id}
          className={version.is_active ? "border-green-200 bg-green-50" : ""}
        >
          <CardContent className="pt-6">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div
                  className={`p-2 rounded-full ${
                    version.status === "approved"
                      ? "bg-green-100 text-green-600"
                      : version.status === "rejected"
                        ? "bg-red-100 text-red-600"
                        : version.status === "pending_approval"
                          ? "bg-blue-100 text-blue-600"
                          : "bg-gray-100 text-gray-600"
                  }`}
                >
                  {STATUS_ICONS[version.status]}
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="font-semibold">Version {version.version}</h3>
                    <Badge variant={STATUS_VARIANTS[version.status]}>
                      {STATUS_LABELS[version.status]}
                    </Badge>
                    {version.is_active && (
                      <Badge variant="outline" className="bg-green-50 text-green-700 border-green-200">
                        Active
                      </Badge>
                    )}
                  </div>
                  <p className="text-sm text-gray-500">
                    Created {new Date(version.created_at).toLocaleString()}
                  </p>
                </div>
              </div>

              {index < versions.length - 1 && (
                <div className="absolute left-8 top-full h-4 w-0.5 bg-gray-200" />
              )}
            </div>

            <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-gray-500">Created by</p>
                <p className="font-medium">
                  {version.created_by?.name || "Unknown"}
                </p>
              </div>

              {version.modified_by && (
                <div>
                  <p className="text-gray-500">Last modified by</p>
                  <p className="font-medium">{version.modified_by.name}</p>
                </div>
              )}

              {version.submitted_to && (
                <div>
                  <p className="text-gray-500">Submitted to</p>
                  <p className="font-medium">{version.submitted_to.name}</p>
                  {version.submitted_at && (
                    <p className="text-xs text-gray-400">
                      {new Date(version.submitted_at).toLocaleString()}
                    </p>
                  )}
                </div>
              )}

              {version.approved_by && (
                <div>
                  <p className="text-gray-500">
                    {version.status === "approved" ? "Approved by" : "Rejected by"}
                  </p>
                  <p className="font-medium">{version.approved_by.name}</p>
                  {version.approved_at && (
                    <p className="text-xs text-gray-400">
                      {new Date(version.approved_at).toLocaleString()}
                    </p>
                  )}
                </div>
              )}
            </div>

            {version.rejection_reason && (
              <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded">
                <p className="text-sm text-red-600">
                  <span className="font-medium">Rejection reason: </span>
                  {version.rejection_reason}
                </p>
              </div>
            )}

            <div className="mt-4 pt-4 border-t">
              <p className="text-sm text-gray-500 mb-2">Configuration</p>
              <div className="grid grid-cols-4 gap-4 text-sm">
                <div>
                  <p className="text-gray-400">Code</p>
                  <p className="font-medium uppercase">
                    {version.code_type}: {version.code}
                  </p>
                </div>
                <div>
                  <p className="text-gray-400">Currency</p>
                  <p className="font-medium">{version.currency}</p>
                </div>
                <div>
                  <p className="text-gray-400">Pricing Model</p>
                  <p className="font-medium capitalize">
                    {version.pricing_model.replace("_", " ")}
                  </p>
                </div>
                <div>
                  <p className="text-gray-400">Draft Version</p>
                  <p className="font-medium">{version.draft_version}</p>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
