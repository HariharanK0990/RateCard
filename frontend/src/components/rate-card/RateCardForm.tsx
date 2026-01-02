import { useState } from "react";
import { useForm, FormProvider } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import {
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { PerAssetForm } from "./PerAssetForm";
import { PerSeatForm } from "./PerSeatForm";
import { useApprovers } from "@/hooks/useRateCards";
import { CURRENCIES } from "@/types";
import { Save, Send, RotateCcw } from "lucide-react";

const formSchema = z.object({
  name: z.string().min(1, "Name is required"),
  code_type: z.enum(["hsn", "sac"]),
  code: z.string().min(1, "Code is required"),
  currency: z.string().min(1, "Currency is required"),
  description: z.string().optional(),
  pricing_model: z.enum(["per_asset", "per_seat"]),
  pricing_config: z.any(),
});

export type RateCardFormValues = z.infer<typeof formSchema>;

interface RateCardFormProps {
  defaultValues?: Partial<RateCardFormValues>;
  onSaveDraft: (values: RateCardFormValues) => Promise<void>;
  onSendForApproval: (values: RateCardFormValues, approverId: string) => Promise<void>;
  isLoading?: boolean;
  mode: "create" | "edit" | "clone";
}

const DEFAULT_PER_ASSET = {
  pricing_type: "flat" as const,
  flat_rate: 0,
  tiers: [],
  surge_pricing: { enabled: false },
};

const DEFAULT_PER_SEAT = {
  seats: [],
};

export function RateCardForm({
  defaultValues,
  onSaveDraft,
  onSendForApproval,
  isLoading,
  mode,
}: RateCardFormProps) {
  const [showApproverDialog, setShowApproverDialog] = useState(false);
  const [selectedApprover, setSelectedApprover] = useState<string>("");

  const { data: approvers, isLoading: approversLoading } = useApprovers();

  const initialValues = {
    name: defaultValues?.name || "",
    code_type: defaultValues?.code_type || "hsn",
    code: defaultValues?.code || "",
    currency: defaultValues?.currency || "USD",
    description: defaultValues?.description || "",
    pricing_model: defaultValues?.pricing_model || "per_asset",
    pricing_config: defaultValues?.pricing_config || DEFAULT_PER_ASSET,
  };

  const form = useForm<RateCardFormValues>({
    resolver: zodResolver(formSchema),
    defaultValues: initialValues,
  });

  const pricingModel = form.watch("pricing_model");
  const isDirty = form.formState.isDirty;

  const handlePricingModelChange = (value: "per_asset" | "per_seat") => {
    form.setValue("pricing_model", value, { shouldDirty: true });
    form.setValue(
      "pricing_config",
      value === "per_asset" ? DEFAULT_PER_ASSET : DEFAULT_PER_SEAT,
      { shouldDirty: true }
    );
  };

  const handleSubmitDraft = form.handleSubmit(async (values) => {
    await onSaveDraft(values);
    form.reset(values); // Reset form state with new values (clears dirty)
  });

  const handleOpenApproverDialog = () => {
    setShowApproverDialog(true);
  };

  const handleConfirmApproval = form.handleSubmit(async (values) => {
    if (selectedApprover) {
      await onSendForApproval(values, selectedApprover);
      setShowApproverDialog(false);
      setSelectedApprover("");
    }
  });

  const handleReset = () => {
    form.reset(initialValues);
  };

  return (
    <FormProvider {...form}>
      <form className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Basic Information</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <FormField
              control={form.control}
              name="name"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Catalog Name *</FormLabel>
                  <FormControl>
                    <Input
                      placeholder="Enter catalog name"
                      {...field}
                      disabled={mode === "edit"}
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <div className="grid grid-cols-2 gap-4">
              <FormField
                control={form.control}
                name="code_type"
                render={({ field }) => (
                  <FormItem className="space-y-3">
                    <FormLabel>Code Type *</FormLabel>
                    <FormControl>
                      <RadioGroup
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                        className="flex gap-4"
                      >
                        <div className="flex items-center space-x-2">
                          <RadioGroupItem value="hsn" id="hsn" />
                          <Label htmlFor="hsn">HSN (Goods)</Label>
                        </div>
                        <div className="flex items-center space-x-2">
                          <RadioGroupItem value="sac" id="sac" />
                          <Label htmlFor="sac">SAC (Services)</Label>
                        </div>
                      </RadioGroup>
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="code"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Code *</FormLabel>
                    <FormControl>
                      <Input placeholder="Enter HSN/SAC code" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>

            <FormField
              control={form.control}
              name="currency"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Currency *</FormLabel>
                  <Select onValueChange={field.onChange} defaultValue={field.value}>
                    <FormControl>
                      <SelectTrigger className="w-48">
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      {CURRENCIES.map((c) => (
                        <SelectItem key={c} value={c}>
                          {c}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="description"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Description</FormLabel>
                  <FormControl>
                    <Textarea
                      placeholder="Enter description (optional)"
                      rows={3}
                      {...field}
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Pricing Model</CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <FormField
              control={form.control}
              name="pricing_model"
              render={({ field }) => (
                <FormItem className="space-y-3">
                  <FormControl>
                    <RadioGroup
                      onValueChange={handlePricingModelChange}
                      value={field.value}
                      className="flex gap-4"
                    >
                      <div className="flex items-center space-x-2">
                        <RadioGroupItem value="per_asset" id="per_asset" />
                        <Label htmlFor="per_asset">Per Asset</Label>
                      </div>
                      <div className="flex items-center space-x-2">
                        <RadioGroupItem value="per_seat" id="per_seat" />
                        <Label htmlFor="per_seat">Per Seat</Label>
                      </div>
                    </RadioGroup>
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <div className="border-t pt-6">
              {pricingModel === "per_asset" ? <PerAssetForm /> : <PerSeatForm />}
            </div>
          </CardContent>
        </Card>

        <div className="flex justify-end gap-4">
          {isDirty && (
            <Button
              type="button"
              variant="ghost"
              onClick={handleReset}
              disabled={isLoading}
            >
              <RotateCcw className="h-4 w-4 mr-2" />
              Reset
            </Button>
          )}
          <Button
            type="button"
            variant="outline"
            onClick={handleSubmitDraft}
            disabled={isLoading || !isDirty}
          >
            <Save className="h-4 w-4 mr-2" />
            Save as Draft
          </Button>
          <Button
            type="button"
            onClick={handleOpenApproverDialog}
            disabled={isLoading || isDirty}
          >
            <Send className="h-4 w-4 mr-2" />
            Send for Approval
          </Button>
        </div>
      </form>

      <Dialog open={showApproverDialog} onOpenChange={setShowApproverDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Select Approver</DialogTitle>
            <DialogDescription>
              Choose who should approve this rate card.
            </DialogDescription>
          </DialogHeader>

          <div className="py-4">
            {approversLoading ? (
              <p className="text-gray-500">Loading approvers...</p>
            ) : approvers && approvers.length > 0 ? (
              <Select value={selectedApprover} onValueChange={setSelectedApprover}>
                <SelectTrigger>
                  <SelectValue placeholder="Select an approver" />
                </SelectTrigger>
                <SelectContent>
                  {approvers.map((approver) => (
                    <SelectItem key={approver.id} value={approver.id}>
                      {approver.name} ({approver.role.toUpperCase()})
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            ) : (
              <p className="text-gray-500">No approvers available</p>
            )}
          </div>

          <DialogFooter>
            <Button variant="outline" onClick={() => setShowApproverDialog(false)}>
              Cancel
            </Button>
            <Button onClick={handleConfirmApproval} disabled={!selectedApprover}>
              <Send className="h-4 w-4 mr-2" />
              Send
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </FormProvider>
  );
}
