import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import api from "@/lib/axios";
import type {
  RateCard,
  ListResponse,
  VersionHistoryResponse,
  CreateRateCardRequest,
  UpdateDraftRequest,
  ChangeStatusRequest,
  CreateDraftRequest,
  RateCardVersion,
  User,
} from "@/types";

// Query keys
export const rateCardKeys = {
  all: ["rate-cards"] as const,
  lists: () => [...rateCardKeys.all, "list"] as const,
  list: (filters: Record<string, string>) => [...rateCardKeys.lists(), filters] as const,
  details: () => [...rateCardKeys.all, "detail"] as const,
  detail: (id: string) => [...rateCardKeys.details(), id] as const,
  versions: (id: string) => [...rateCardKeys.all, "versions", id] as const,
};

// Queries
export function useRateCards(filters: { status?: string; limit?: number; offset?: number } = {}) {
  return useQuery({
    queryKey: rateCardKeys.list(filters as Record<string, string>),
    queryFn: async () => {
      const params = new URLSearchParams();
      if (filters.status) params.set("status", filters.status);
      if (filters.limit) params.set("limit", String(filters.limit));
      if (filters.offset) params.set("offset", String(filters.offset));

      const { data } = await api.get<ListResponse<RateCard>>(
        `/rate-cards${params.toString() ? `?${params}` : ""}`
      );
      return data;
    },
  });
}

export function useRateCard(id: string) {
  return useQuery({
    queryKey: rateCardKeys.detail(id),
    queryFn: async () => {
      const { data } = await api.get<RateCard>(`/rate-cards/${id}`);
      return data;
    },
    enabled: !!id,
  });
}

export function useRateCardVersions(id: string) {
  return useQuery({
    queryKey: rateCardKeys.versions(id),
    queryFn: async () => {
      const { data } = await api.get<VersionHistoryResponse>(`/rate-cards/${id}/versions`);
      return data;
    },
    enabled: !!id,
  });
}

export function usePendingApprovals() {
  return useRateCards({ status: "pending_approval" });
}

export function useUsers(roles?: string[]) {
  const rolesParam = roles?.join(",");
  return useQuery({
    queryKey: ["users", rolesParam],
    queryFn: async () => {
      const params = rolesParam ? `?roles=${rolesParam}` : "";
      const { data } = await api.get<{ users: User[] }>(`/users${params}`);
      return data.users;
    },
  });
}

export function useApprovers() {
  return useUsers(["cco", "sales_lead"]);
}

// Mutations
export function useCreateRateCard() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (request: CreateRateCardRequest) => {
      const { data } = await api.post<RateCard>("/rate-cards", request);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: rateCardKeys.lists() });
    },
  });
}

export function useCreateDraft(rateCardId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (request: CreateDraftRequest) => {
      const { data } = await api.post<RateCardVersion>(
        `/rate-cards/${rateCardId}/draft`,
        request
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: rateCardKeys.detail(rateCardId) });
      queryClient.invalidateQueries({ queryKey: rateCardKeys.versions(rateCardId) });
      queryClient.invalidateQueries({ queryKey: rateCardKeys.lists() });
    },
  });
}

export function useUpdateDraft(versionId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (request: UpdateDraftRequest) => {
      const { data } = await api.put<RateCardVersion>(
        `/rate-cards/version/${versionId}`,
        request
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: rateCardKeys.all });
    },
  });
}

export function useChangeStatus(versionId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (request: ChangeStatusRequest) => {
      const { data } = await api.put<RateCardVersion>(
        `/rate-cards/version/${versionId}/status`,
        request
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: rateCardKeys.all });
    },
  });
}
