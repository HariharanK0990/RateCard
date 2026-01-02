// User types
export type UserRole = "crm" | "cco" | "sales_lead" | "bu_head" | "finance" | "pm" | "tl";

export interface User {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  created_at: string;
  updated_at: string;
}

export interface UserInfo {
  id: string;
  name: string;
  email: string;
}

// Rate Card types
export type VersionStatus = "draft" | "pending_approval" | "approved" | "rejected";
export type PricingModel = "per_asset" | "per_seat";
export type CodeType = "hsn" | "sac";

// Pricing config types
export interface PricingTier {
  from_units: number;
  to_units: number | null;
  rate: number;
}

export interface MinimumGuarantee {
  type: "unit" | "invoice_value";
  value: number;
  frequency: "monthly";
}

export interface SurgePricing {
  enabled: boolean;
  threshold_units?: number;
  frequency?: "daily" | "weekly" | "monthly";
  surge_rate?: number;
}

export interface PerAssetPricing {
  pricing_type: "flat" | "tiered";
  flat_rate?: number;
  tiers?: PricingTier[];
  tier_rolling?: "monthly" | "last_3_months" | null;
  rework_rate?: number;
  minimum_guarantee?: MinimumGuarantee;
  surge_pricing?: SurgePricing;
}

export interface SeatRole {
  role: "pm" | "tl" | "qc" | "processor" | "other";
  role_other?: string;
  seats: number;
  seat_type: "normal" | "surge";
  rate: number;
  rate_period: "per_hour" | "per_day" | "per_month";
}

export interface PerSeatPricing {
  seats: SeatRole[];
}

export type PricingConfig = PerAssetPricing | PerSeatPricing;

// Rate Card Version
export interface RateCardVersion {
  id: string;
  rate_card_id: string;
  version: number;
  status: VersionStatus;
  is_active: boolean;
  draft_version: number;
  code_type: CodeType;
  code: string;
  pricing_model: PricingModel;
  pricing_config: PricingConfig;
  currency: string;
  description: string | null;
  created_by_id: string;
  modified_by_id: string | null;
  submitted_to_id: string | null;
  submitted_at: string | null;
  approved_by_id: string | null;
  approved_at: string | null;
  rejection_reason: string | null;
  created_at: string;
  updated_at: string;
}

// Rate Card Version with user info (from versions endpoint)
export interface RateCardVersionWithUsers extends Omit<RateCardVersion,
  "created_by_id" | "modified_by_id" | "submitted_to_id" | "approved_by_id"
> {
  created_by: UserInfo | null;
  modified_by: UserInfo | null;
  submitted_to: UserInfo | null;
  approved_by: UserInfo | null;
}

// Rate Card
export interface RateCard {
  id: string;
  name: string;
  created_at: string;
  updated_at: string;
  versions?: RateCardVersion[];
}

// API Response types
export interface ListResponse<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}

export interface VersionHistoryResponse {
  rate_card: {
    id: string;
    name: string;
  };
  versions: RateCardVersionWithUsers[];
  total_versions: number;
}

// Request types
export interface CreateRateCardRequest {
  name: string;
  code_type: CodeType;
  code: string;
  currency: string;
  pricing_model: PricingModel;
  pricing_config: PerAssetPricing | PerSeatPricing;
  description?: string;
  submitted_to?: string;
}

export interface UpdateDraftRequest {
  draft_version: number;
  code_type?: CodeType;
  code?: string;
  pricing_model?: PricingModel;
  currency?: string;
  pricing_config?: PerAssetPricing | PerSeatPricing;
  description?: string;
}

export interface ChangeStatusRequest {
  draft_version: number;
  status: VersionStatus;
  submitted_to?: string;
  rejection_reason?: string;
}

export interface CreateDraftRequest {
  code_type?: CodeType;
  code?: string;
  pricing_model?: PricingModel;
  currency?: string;
  pricing_config?: PerAssetPricing | PerSeatPricing;
  description?: string;
}

// Helper functions
export function canEdit(role: UserRole): boolean {
  return role === "crm";
}

export function canApprove(role: UserRole): boolean {
  return role === "cco" || role === "sales_lead";
}

export function canView(role: UserRole): boolean {
  return ["crm", "cco", "sales_lead", "bu_head", "finance"].includes(role);
}

export const CURRENCIES = ["USD", "EUR", "INR", "GBP"] as const;
export type Currency = typeof CURRENCIES[number];
