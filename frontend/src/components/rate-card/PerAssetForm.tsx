import { useFieldArray, useFormContext } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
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
import { Plus, Trash2 } from "lucide-react";

export function PerAssetForm() {
  const form = useFormContext();
  const pricingType = form.watch("pricing_config.pricing_type");
  const surgeEnabled = form.watch("pricing_config.surge_pricing.enabled");

  const { fields, append, remove } = useFieldArray({
    control: form.control,
    name: "pricing_config.tiers",
  });

  return (
    <div className="space-y-6">
      <FormField
        control={form.control}
        name="pricing_config.pricing_type"
        render={({ field }) => (
          <FormItem className="space-y-3">
            <FormLabel>Pricing Type</FormLabel>
            <FormControl>
              <RadioGroup
                onValueChange={field.onChange}
                defaultValue={field.value}
                className="flex gap-4"
              >
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="flat" id="flat" />
                  <Label htmlFor="flat">Flat Rate</Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="tiered" id="tiered" />
                  <Label htmlFor="tiered">Tiered</Label>
                </div>
              </RadioGroup>
            </FormControl>
            <FormMessage />
          </FormItem>
        )}
      />

      {pricingType === "flat" && (
        <FormField
          control={form.control}
          name="pricing_config.flat_rate"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Flat Rate</FormLabel>
              <FormControl>
                <Input
                  type="number"
                  step="0.01"
                  placeholder="0.00"
                  {...field}
                  onChange={(e) => field.onChange(parseFloat(e.target.value) || 0)}
                />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
      )}

      {pricingType === "tiered" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <Label>Pricing Tiers</Label>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => append({ from_units: 0, to_units: null, rate: 0 })}
            >
              <Plus className="h-4 w-4 mr-2" />
              Add Tier
            </Button>
          </div>

          {fields.length === 0 ? (
            <p className="text-sm text-gray-500">No tiers added yet</p>
          ) : (
            <div className="space-y-3">
              {fields.map((field, index) => (
                <div
                  key={field.id}
                  className="flex items-end gap-3 p-3 border rounded-lg"
                >
                  <FormField
                    control={form.control}
                    name={`pricing_config.tiers.${index}.from_units`}
                    render={({ field }) => (
                      <FormItem className="flex-1">
                        <FormLabel>From Units</FormLabel>
                        <FormControl>
                          <Input
                            type="number"
                            {...field}
                            onChange={(e) =>
                              field.onChange(parseInt(e.target.value) || 0)
                            }
                          />
                        </FormControl>
                      </FormItem>
                    )}
                  />
                  <FormField
                    control={form.control}
                    name={`pricing_config.tiers.${index}.to_units`}
                    render={({ field }) => (
                      <FormItem className="flex-1">
                        <FormLabel>To Units</FormLabel>
                        <FormControl>
                          <Input
                            type="number"
                            placeholder="∞"
                            {...field}
                            value={field.value ?? ""}
                            onChange={(e) =>
                              field.onChange(
                                e.target.value ? parseInt(e.target.value) : null
                              )
                            }
                          />
                        </FormControl>
                      </FormItem>
                    )}
                  />
                  <FormField
                    control={form.control}
                    name={`pricing_config.tiers.${index}.rate`}
                    render={({ field }) => (
                      <FormItem className="flex-1">
                        <FormLabel>Rate</FormLabel>
                        <FormControl>
                          <Input
                            type="number"
                            step="0.01"
                            {...field}
                            onChange={(e) =>
                              field.onChange(parseFloat(e.target.value) || 0)
                            }
                          />
                        </FormControl>
                      </FormItem>
                    )}
                  />
                  <Button
                    type="button"
                    variant="ghost"
                    size="icon"
                    onClick={() => remove(index)}
                  >
                    <Trash2 className="h-4 w-4 text-red-500" />
                  </Button>
                </div>
              ))}
            </div>
          )}

          <FormField
            control={form.control}
            name="pricing_config.tier_rolling"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Tier Rolling</FormLabel>
                <Select onValueChange={field.onChange} defaultValue={field.value || ""}>
                  <FormControl>
                    <SelectTrigger>
                      <SelectValue placeholder="None" />
                    </SelectTrigger>
                  </FormControl>
                  <SelectContent>
                    <SelectItem value="none">None</SelectItem>
                    <SelectItem value="monthly">Monthly</SelectItem>
                    <SelectItem value="last_3_months">Last 3 Months</SelectItem>
                  </SelectContent>
                </Select>
                <FormMessage />
              </FormItem>
            )}
          />
        </div>
      )}

      <FormField
        control={form.control}
        name="pricing_config.rework_rate"
        render={({ field }) => (
          <FormItem>
            <FormLabel>Rework Rate (Optional)</FormLabel>
            <FormControl>
              <Input
                type="number"
                step="0.01"
                placeholder="0.00"
                {...field}
                value={field.value ?? ""}
                onChange={(e) =>
                  field.onChange(e.target.value ? parseFloat(e.target.value) : undefined)
                }
              />
            </FormControl>
            <FormMessage />
          </FormItem>
        )}
      />

      <div className="space-y-4 p-4 border rounded-lg">
        <FormField
          control={form.control}
          name="pricing_config.surge_pricing.enabled"
          render={({ field }) => (
            <FormItem className="flex items-center justify-between">
              <FormLabel>Enable Surge Pricing</FormLabel>
              <FormControl>
                <Switch checked={field.value} onCheckedChange={field.onChange} />
              </FormControl>
            </FormItem>
          )}
        />

        {surgeEnabled && (
          <div className="grid grid-cols-3 gap-4">
            <FormField
              control={form.control}
              name="pricing_config.surge_pricing.threshold_units"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Threshold Units</FormLabel>
                  <FormControl>
                    <Input
                      type="number"
                      {...field}
                      onChange={(e) => field.onChange(parseInt(e.target.value) || 0)}
                    />
                  </FormControl>
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="pricing_config.surge_pricing.frequency"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Frequency</FormLabel>
                  <Select onValueChange={field.onChange} defaultValue={field.value}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      <SelectItem value="daily">Daily</SelectItem>
                      <SelectItem value="weekly">Weekly</SelectItem>
                      <SelectItem value="monthly">Monthly</SelectItem>
                    </SelectContent>
                  </Select>
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="pricing_config.surge_pricing.surge_rate"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Surge Rate</FormLabel>
                  <FormControl>
                    <Input
                      type="number"
                      step="0.01"
                      {...field}
                      onChange={(e) => field.onChange(parseFloat(e.target.value) || 0)}
                    />
                  </FormControl>
                </FormItem>
              )}
            />
          </div>
        )}
      </div>
    </div>
  );
}
