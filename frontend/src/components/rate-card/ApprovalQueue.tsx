import { Link } from "@tanstack/react-router";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Button } from "@/components/ui/button";
import { usePendingApprovals } from "@/hooks/useRateCards";
import type { RateCard, RateCardVersion } from "@/types";
import { Check, X, Eye } from "lucide-react";

function getLatestVersion(versions: RateCardVersion[] | undefined): RateCardVersion | null {
  if (!versions || versions.length === 0) return null;
  return versions.reduce((latest, v) => (v.version > latest.version ? v : latest), versions[0]);
}

export function ApprovalQueue() {
  const { data, isLoading, error } = usePendingApprovals();

  if (isLoading) {
    return <div className="text-center py-4 text-gray-500">Loading...</div>;
  }

  if (error) {
    return (
      <div className="text-center py-4 text-red-500">
        Error loading approvals: {error.message}
      </div>
    );
  }

  const rateCards = data?.items || [];

  if (rateCards.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500 border rounded-lg bg-gray-50">
        No pending approvals
      </div>
    );
  }

  return (
    <div className="border rounded-lg">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Name</TableHead>
            <TableHead>Version</TableHead>
            <TableHead>Submitted At</TableHead>
            <TableHead className="w-32">Actions</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {rateCards.map((rc) => (
            <ApprovalRow key={rc.id} rateCard={rc} />
          ))}
        </TableBody>
      </Table>
    </div>
  );
}

function ApprovalRow({ rateCard }: { rateCard: RateCard }) {
  const latestVersion = getLatestVersion(rateCard.versions);

  if (!latestVersion || latestVersion.status !== "pending_approval") {
    return null;
  }

  return (
    <TableRow>
      <TableCell>
        <Link
          to="/dashboard/rate-cards/$id"
          params={{ id: rateCard.id }}
          className="font-medium hover:underline"
        >
          {rateCard.name}
        </Link>
      </TableCell>
      <TableCell>v{latestVersion.version}</TableCell>
      <TableCell className="text-gray-500 text-sm">
        {latestVersion.submitted_at
          ? new Date(latestVersion.submitted_at).toLocaleString()
          : "-"}
      </TableCell>
      <TableCell>
        <div className="flex items-center gap-1">
          <Button variant="ghost" size="icon" asChild>
            <Link to="/dashboard/rate-cards/$id" params={{ id: rateCard.id }}>
              <Eye className="h-4 w-4" />
            </Link>
          </Button>
          <Button
            variant="ghost"
            size="icon"
            className="text-green-600 hover:text-green-700 hover:bg-green-50"
            asChild
          >
            <Link
              to="/dashboard/rate-cards/$id"
              params={{ id: rateCard.id }}
              search={{ action: "approve" }}
            >
              <Check className="h-4 w-4" />
            </Link>
          </Button>
          <Button
            variant="ghost"
            size="icon"
            className="text-red-600 hover:text-red-700 hover:bg-red-50"
            asChild
          >
            <Link
              to="/dashboard/rate-cards/$id"
              params={{ id: rateCard.id }}
              search={{ action: "reject" }}
            >
              <X className="h-4 w-4" />
            </Link>
          </Button>
        </div>
      </TableCell>
    </TableRow>
  );
}
