import { useFieldArray, useFormContext } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  FormControl,
  FormField,
  FormItem,
  FormLabel,
} from "@/components/ui/form";
import { Plus, Trash2 } from "lucide-react";

const ROLES = [
  { value: "pm", label: "PM" },
  { value: "tl", label: "TL" },
  { value: "qc", label: "QC" },
  { value: "processor", label: "Processor" },
  { value: "other", label: "Other" },
];

const SEAT_TYPES = [
  { value: "normal", label: "Normal" },
  { value: "surge", label: "Surge" },
];

const RATE_PERIODS = [
  { value: "per_hour", label: "Per Hour" },
  { value: "per_day", label: "Per Day" },
  { value: "per_month", label: "Per Month" },
];

export function PerSeatForm() {
  const form = useFormContext();

  const { fields, append, remove } = useFieldArray({
    control: form.control,
    name: "pricing_config.seats",
  });

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <Label>Seat Roles</Label>
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={() =>
            append({
              role: "processor",
              seats: 1,
              seat_type: "normal",
              rate: 0,
              rate_period: "per_hour",
            })
          }
        >
          <Plus className="h-4 w-4 mr-2" />
          Add Seat
        </Button>
      </div>

      {fields.length === 0 ? (
        <p className="text-sm text-gray-500">No seats added yet</p>
      ) : (
        <div className="space-y-3">
          {fields.map((field, index) => {
            const role = form.watch(`pricing_config.seats.${index}.role`);
            return (
              <div
                key={field.id}
                className="p-4 border rounded-lg space-y-4"
              >
                <div className="flex items-end gap-3">
                  <FormField
                    control={form.control}
                    name={`pricing_config.seats.${index}.role`}
                    render={({ field }) => (
                      <FormItem className="flex-1">
                        <FormLabel>Role</FormLabel>
                        <Select
                          onValueChange={field.onChange}
                          defaultValue={field.value}
                        >
                          <FormControl>
                            <SelectTrigger>
                              <SelectValue />
                            </SelectTrigger>
                          </FormControl>
                          <SelectContent>
                            {ROLES.map((r) => (
                              <SelectItem key={r.value} value={r.value}>
                                {r.label}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </FormItem>
                    )}
                  />

                  {role === "other" && (
                    <FormField
                      control={form.control}
                      name={`pricing_config.seats.${index}.role_other`}
                      render={({ field }) => (
                        <FormItem className="flex-1">
                          <FormLabel>Custom Role Name</FormLabel>
                          <FormControl>
                            <Input placeholder="Enter role name" {...field} />
                          </FormControl>
                        </FormItem>
                      )}
                    />
                  )}

                  <FormField
                    control={form.control}
                    name={`pricing_config.seats.${index}.seats`}
                    render={({ field }) => (
                      <FormItem className="w-24">
                        <FormLabel>Seats</FormLabel>
                        <FormControl>
                          <Input
                            type="number"
                            min="1"
                            {...field}
                            onChange={(e) =>
                              field.onChange(parseInt(e.target.value) || 1)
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

                <div className="flex items-end gap-3">
                  <FormField
                    control={form.control}
                    name={`pricing_config.seats.${index}.seat_type`}
                    render={({ field }) => (
                      <FormItem className="flex-1">
                        <FormLabel>Seat Type</FormLabel>
                        <Select
                          onValueChange={field.onChange}
                          defaultValue={field.value}
                        >
                          <FormControl>
                            <SelectTrigger>
                              <SelectValue />
                            </SelectTrigger>
                          </FormControl>
                          <SelectContent>
                            {SEAT_TYPES.map((t) => (
                              <SelectItem key={t.value} value={t.value}>
                                {t.label}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </FormItem>
                    )}
                  />

                  <FormField
                    control={form.control}
                    name={`pricing_config.seats.${index}.rate`}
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

                  <FormField
                    control={form.control}
                    name={`pricing_config.seats.${index}.rate_period`}
                    render={({ field }) => (
                      <FormItem className="flex-1">
                        <FormLabel>Rate Period</FormLabel>
                        <Select
                          onValueChange={field.onChange}
                          defaultValue={field.value}
                        >
                          <FormControl>
                            <SelectTrigger>
                              <SelectValue />
                            </SelectTrigger>
                          </FormControl>
                          <SelectContent>
                            {RATE_PERIODS.map((p) => (
                              <SelectItem key={p.value} value={p.value}>
                                {p.label}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </FormItem>
                    )}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
