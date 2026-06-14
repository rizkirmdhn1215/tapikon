"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Save } from "lucide-react";
import { useEffect, useState } from "react";
import { AppLayout } from "@/components/layout/app-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { api } from "@/lib/api";

export default function EndpointPage() {
  const queryClient = useQueryClient();
  const { data, isLoading } = useQuery({ queryKey: ["endpoint-config"], queryFn: api.endpointConfig.get });

  const [form, setForm] = useState({
    endpoint_ph_min: 6.8,
    endpoint_ph_max: 7.2,
    approaching_ph_min: 6.0,
    approaching_ph_max: 8.0,
    over_titrated_ph: 8.5,
    under_titrated_ph: 5.5,
  });

  useEffect(() => {
    if (data) {
      setForm({
        endpoint_ph_min: data.endpoint_ph_min,
        endpoint_ph_max: data.endpoint_ph_max,
        approaching_ph_min: data.approaching_ph_min,
        approaching_ph_max: data.approaching_ph_max,
        over_titrated_ph: data.over_titrated_ph,
        under_titrated_ph: data.under_titrated_ph,
      });
    }
  }, [data]);

  const saveMutation = useMutation({
    mutationFn: () => api.endpointConfig.update(form),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["endpoint-config"] }),
  });

  const fields = [
    { key: "endpoint_ph_min", label: "Endpoint pH Min", desc: "Batas bawah titik ekivalen" },
    { key: "endpoint_ph_max", label: "Endpoint pH Max", desc: "Batas atas titik ekivalen" },
    { key: "approaching_ph_min", label: "Approaching pH Min", desc: "Mendekati endpoint (bawah)" },
    { key: "approaching_ph_max", label: "Approaching pH Max", desc: "Mendekati endpoint (atas)" },
    { key: "over_titrated_ph", label: "Over Titrated pH", desc: "Ambang over-titration" },
    { key: "under_titrated_ph", label: "Under Titrated pH", desc: "Ambang belum titrasi" },
  ] as const;

  return (
    <AppLayout title="Endpoint Detection Config" description="Atur rules deteksi titik akhir titrasi asam basa">
      <Card className="max-w-2xl">
        <CardHeader>
          <CardTitle className="text-lg">Configurable Rules</CardTitle>
          <CardDescription>
            Status output: Not Started → Approaching Endpoint → Endpoint Reached → Over Titrated
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {isLoading && <p className="text-muted-foreground">Memuat...</p>}
          {fields.map(({ key, label, desc }) => (
            <div key={key}>
              <Label htmlFor={key}>{label}</Label>
              <Input
                id={key}
                type="number"
                step="0.1"
                min="0"
                max="14"
                value={form[key]}
                onChange={(e) => setForm({ ...form, [key]: +e.target.value })}
                className="mt-1"
              />
              <p className="text-xs text-muted-foreground mt-0.5">{desc}</p>
            </div>
          ))}
          <Button onClick={() => saveMutation.mutate()} disabled={saveMutation.isPending}>
            <Save className="h-4 w-4" />
            {saveMutation.isPending ? "Menyimpan..." : "Simpan Konfigurasi"}
          </Button>
          {saveMutation.isSuccess && <p className="text-sm text-emerald-600">Konfigurasi berhasil disimpan.</p>}
        </CardContent>
      </Card>
    </AppLayout>
  );
}
