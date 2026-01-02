import { useState } from "react";
import { Link } from "@tanstack/react-router";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useRateCards } from "@/hooks/useRateCards";
import { useAuth } from "@/hooks/useAuth";
import type { RateCard, RateCardVersion, VersionStatus } from "@/types";
import { Pencil, Copy, Eye } from "lucide-react";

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

function getLatestVersion(versions: RateCardVersion[] | undefined): RateCardVersion | null {
  if (!versions || versions.length === 0) return null;
  return versions.reduce((latest, v) => (v.version > latest.version ? v : latest), versions[0]);
}

function getActiveVersion(versions: RateCardVersion[] | undefined): RateCardVersion | null {
  if (!versions) return null;
  return versions.find((v) => v.is_active) || null;
}

function hasPendingDraft(versions: RateCardVersion[] | undefined): boolean {
  if (!versions) return false;
  const active = getActiveVersion(versions);
  const latest = getLatestVersion(versions);
  return !!active && !!latest && latest.version > active.version;
}

export function RateCardTable() {
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const { canEdit } = useAuth();

  const { data, isLoading, error } = useRateCards(
    statusFilter !== "all" ? { status: statusFilter } : {}
  );

  if (isLoading) {
    return <div className="text-center py-8 text-gray-500">Loading...</div>;
  }

  if (error) {
    return (
      <div className="text-center py-8 text-red-500">
        Error loading rate cards: {error.message}
      </div>
    );
  }

  const rateCards = data?.items || [];

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-4">
        <Select value={statusFilter} onValueChange={setStatusFilter}>
          <SelectTrigger className="w-48">
            <SelectValue placeholder="Filter by status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Statuses</SelectItem>
            <SelectItem value="draft">Draft</SelectItem>
            <SelectItem value="pending_approval">Pending Approval</SelectItem>
            <SelectItem value="approved">Approved</SelectItem>
            <SelectItem value="rejected">Rejected</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div className="border rounded-lg">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Name</TableHead>
              <TableHead>Currency</TableHead>
              <TableHead>Code</TableHead>
              <TableHead>Pricing Model</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Updated</TableHead>
              <TableHead className="w-24">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {rateCards.length === 0 ? (
              <TableRow>
                <TableCell colSpan={7} className="text-center text-gray-500 py-8">
                  No rate cards found
                </TableCell>
              </TableRow>
            ) : (
              rateCards.map((rc) => <RateCardRow key={rc.id} rateCard={rc} canEdit={canEdit} />)
            )}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}

function RateCardRow({ rateCard, canEdit }: { rateCard: RateCard; canEdit: boolean }) {
  const latestVersion = getLatestVersion(rateCard.versions);
  const activeVersion = getActiveVersion(rateCard.versions);
  const hasDraft = hasPendingDraft(rateCard.versions);

  if (!latestVersion) {
    return null;
  }

  // Show active version info if exists, otherwise show latest
  const displayVersion = activeVersion || latestVersion;

  const isEditable =
    latestVersion.status === "draft" || latestVersion.status === "rejected";

  return (
    <TableRow className="cursor-pointer hover:bg-gray-50">
      <TableCell>
        <Link
          to="/dashboard/rate-cards/$id"
          params={{ id: rateCard.id }}
          className="font-medium hover:underline"
        >
          {rateCard.name}
        </Link>
      </TableCell>
      <TableCell>{displayVersion.currency}</TableCell>
      <TableCell>
        <span className="uppercase text-xs text-gray-500 mr-1">
          {displayVersion.code_type}
        </span>
        {displayVersion.code}
      </TableCell>
      <TableCell className="capitalize">
        {displayVersion.pricing_model.replace("_", " ")}
      </TableCell>
      <TableCell>
        <div className="flex items-center gap-2">
          <Badge variant={STATUS_VARIANTS[displayVersion.status]}>
            {STATUS_LABELS[displayVersion.status]}
          </Badge>
          {hasDraft && (
            <Badge variant="secondary" className="text-xs">
              v{latestVersion.version} {STATUS_LABELS[latestVersion.status].toLowerCase()}
            </Badge>
          )}
        </div>
      </TableCell>
      <TableCell className="text-gray-500 text-sm">
        {new Date(latestVersion.updated_at).toLocaleDateString()}
      </TableCell>
      <TableCell>
        <div className="flex items-center gap-1">
          <Button variant="ghost" size="icon" asChild>
            <Link to="/dashboard/rate-cards/$id" params={{ id: rateCard.id }}>
              <Eye className="h-4 w-4" />
            </Link>
          </Button>
          {canEdit && isEditable && (
            <Button variant="ghost" size="icon" asChild>
              <Link
                to="/dashboard/rate-cards/$id/edit"
                params={{ id: rateCard.id }}
              >
                <Pencil className="h-4 w-4" />
              </Link>
            </Button>
          )}
          {canEdit && (
            <Button variant="ghost" size="icon" asChild>
              <Link
                to="/dashboard/rate-cards/clone/$id"
                params={{ id: rateCard.id }}
              >
                <Copy className="h-4 w-4" />
              </Link>
            </Button>
          )}
        </div>
      </TableCell>
    </TableRow>
  );
}
