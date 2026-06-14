"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, Trash2, Upload } from "lucide-react";
import { useRef, useState } from "react";
import { AppLayout } from "@/components/layout/app-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { api } from "@/lib/api";

export default function DatasetsPage() {
  const queryClient = useQueryClient();
  const fileRef = useRef<HTMLInputElement>(null);
  const [form, setForm] = useState({
    solution_name: "",
    indicator_type: "Phenolphthalein",
    actual_ph: "",
    lighting_condition: "Natural",
    camera_angle: "Top",
    distance_cm: "15",
  });

  const { data, isLoading } = useQuery({
    queryKey: ["datasets"],
    queryFn: () => api.datasets.list(),
  });

  const uploadMutation = useMutation({
    mutationFn: async () => {
      const file = fileRef.current?.files?.[0];
      if (!file) throw new Error("Pilih gambar terlebih dahulu");
      const fd = new FormData();
      fd.append("file", file);
      fd.append("solution_name", form.solution_name);
      fd.append("indicator_type", form.indicator_type);
      if (form.actual_ph) fd.append("actual_ph", form.actual_ph);
      fd.append("lighting_condition", form.lighting_condition);
      fd.append("camera_angle", form.camera_angle);
      if (form.distance_cm) fd.append("distance_cm", form.distance_cm);
      return api.datasets.upload(fd);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["datasets"] });
      if (fileRef.current) fileRef.current.value = "";
    },
  });

  const deleteMutation = useMutation({
    mutationFn: api.datasets.delete,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["datasets"] }),
  });

  return (
    <AppLayout title="Dataset Manager" description="Upload, preview, dan kelola dataset gambar titrasi">
      <div className="grid gap-8 lg:grid-cols-3">
        <Card className="lg:col-span-1">
          <CardHeader>
            <CardTitle className="text-lg">Upload Gambar</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="file">Gambar</Label>
              <Input id="file" type="file" accept="image/*" ref={fileRef} capture="environment" className="mt-1" />
            </div>
            <div>
              <Label htmlFor="solution">Nama Larutan</Label>
              <Input id="solution" value={form.solution_name} onChange={(e) => setForm({ ...form, solution_name: e.target.value })} placeholder="HCl + NaOH" />
            </div>
            <div>
              <Label htmlFor="indicator">Jenis Indikator</Label>
              <Input id="indicator" value={form.indicator_type} onChange={(e) => setForm({ ...form, indicator_type: e.target.value })} />
            </div>
            <div>
              <Label htmlFor="ph">pH Aktual</Label>
              <Input id="ph" type="number" step="0.01" min="0" max="14" value={form.actual_ph} onChange={(e) => setForm({ ...form, actual_ph: e.target.value })} placeholder="7.0" />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <Label>Pencahayaan</Label>
                <Input value={form.lighting_condition} onChange={(e) => setForm({ ...form, lighting_condition: e.target.value })} />
              </div>
              <div>
                <Label>Jarak (cm)</Label>
                <Input type="number" value={form.distance_cm} onChange={(e) => setForm({ ...form, distance_cm: e.target.value })} />
              </div>
            </div>
            <Button className="w-full" onClick={() => uploadMutation.mutate()} disabled={uploadMutation.isPending}>
              <Upload className="h-4 w-4" />
              {uploadMutation.isPending ? "Mengupload..." : "Upload Dataset"}
            </Button>
            {uploadMutation.error && <p className="text-sm text-destructive">{(uploadMutation.error as Error).message}</p>}
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="text-lg">Daftar Dataset ({data?.total ?? 0})</CardTitle>
            <a href={api.datasets.export()} download>
              <Button variant="outline" size="sm"><Download className="h-4 w-4" /> Export CSV</Button>
            </a>
          </CardHeader>
          <CardContent>
            {isLoading && <p className="text-muted-foreground">Memuat...</p>}
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left text-muted-foreground">
                    <th className="pb-3 pr-4">Larutan</th>
                    <th className="pb-3 pr-4">Indikator</th>
                    <th className="pb-3 pr-4">pH</th>
                    <th className="pb-3 pr-4">Tanggal</th>
                    <th className="pb-3">Aksi</th>
                  </tr>
                </thead>
                <tbody>
                  {data?.items.map((ds) => (
                    <tr key={ds.id} className="border-b">
                      <td className="py-3 pr-4 font-medium">{ds.solution_name}</td>
                      <td className="py-3 pr-4">{ds.indicator_type}</td>
                      <td className="py-3 pr-4">{ds.actual_ph ?? "—"}</td>
                      <td className="py-3 pr-4 text-muted-foreground">{new Date(ds.created_at).toLocaleDateString("id-ID")}</td>
                      <td className="py-3">
                        <Button variant="ghost" size="icon" onClick={() => deleteMutation.mutate(ds.id)}>
                          <Trash2 className="h-4 w-4 text-destructive" />
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {!isLoading && data?.items.length === 0 && (
                <p className="py-8 text-center text-muted-foreground">Belum ada dataset. Upload gambar titrasi pertama.</p>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}
