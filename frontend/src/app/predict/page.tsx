"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Camera, Upload } from "lucide-react";
import { useRef, useState } from "react";
import { AppLayout } from "@/components/layout/app-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { api, ModelType } from "@/lib/api";
import { getEndpointColor } from "@/lib/utils";

const MODEL_OPTIONS: { value: ModelType; label: string }[] = [
  { value: "CNN", label: "CNN Regression" },
  { value: "RANDOM_FOREST", label: "Random Forest (Color Features)" },
  { value: "HYBRID", label: "Hybrid CNN + Color" },
];

export default function PredictPage() {
  const queryClient = useQueryClient();
  const fileRef = useRef<HTMLInputElement>(null);
  const cameraRef = useRef<HTMLInputElement>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [modelType, setModelType] = useState<ModelType>("CNN");
  const [result, setResult] = useState<Awaited<ReturnType<typeof api.predictions.predict>> | null>(null);

  const { data: history } = useQuery({
    queryKey: ["predictions"],
    queryFn: () => api.predictions.list(),
  });

  const predictMutation = useMutation({
    mutationFn: async (file: File) => {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("model_type", modelType);
      return api.predictions.predict(fd);
    },
    onSuccess: (data) => {
      setResult(data);
      queryClient.invalidateQueries({ queryKey: ["predictions"] });
    },
  });

  const handleFile = (file: File | undefined) => {
    if (!file) return;
    setPreview(URL.createObjectURL(file));
    predictMutation.mutate(file);
  };

  return (
    <AppLayout title="Prediksi pH" description="Capture atau upload gambar indikator titrasi untuk estimasi pH">
      <div className="grid gap-8 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Input Gambar</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Model</Label>
              <select
                className="mt-1 flex h-10 w-full rounded-md border border-input bg-background px-3 text-sm"
                value={modelType}
                onChange={(e) => setModelType(e.target.value as ModelType)}
              >
                {MODEL_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>{o.label}</option>
                ))}
              </select>
            </div>

            {preview && (
              <div className="relative aspect-square overflow-hidden rounded-lg border bg-slate-100">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={preview} alt="Preview" className="h-full w-full object-contain" />
              </div>
            )}

            <div className="grid grid-cols-2 gap-3">
              <div>
                <input type="file" accept="image/*" capture="environment" ref={cameraRef} className="hidden" onChange={(e) => handleFile(e.target.files?.[0])} />
                <Button variant="outline" className="w-full" onClick={() => cameraRef.current?.click()}>
                  <Camera className="h-4 w-4" /> Kamera
                </Button>
              </div>
              <div>
                <input type="file" accept="image/*" ref={fileRef} className="hidden" onChange={(e) => handleFile(e.target.files?.[0])} />
                <Button className="w-full" onClick={() => fileRef.current?.click()}>
                  <Upload className="h-4 w-4" /> Upload
                </Button>
              </div>
            </div>

            {predictMutation.isPending && <p className="text-sm text-muted-foreground animate-pulse">Menganalisis gambar...</p>}
            {predictMutation.error && <p className="text-sm text-destructive">{(predictMutation.error as Error).message}</p>}
          </CardContent>
        </Card>

        <div className="space-y-6">
          {result && (
            <Card className="border-emerald-200 bg-emerald-50/50">
              <CardHeader>
                <CardTitle className="text-lg">Hasil Prediksi</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="text-center">
                  <p className="text-sm text-muted-foreground">pH Terprediksi</p>
                  <p className="text-5xl font-bold text-emerald-700">{result.predicted_ph.toFixed(2)}</p>
                </div>
                <div className="flex justify-center gap-4">
                  <div className="text-center">
                    <p className="text-xs text-muted-foreground">Confidence</p>
                    <p className="text-xl font-semibold">{result.confidence.toFixed(1)}%</p>
                  </div>
                  <div className="text-center">
                    <p className="text-xs text-muted-foreground">Model</p>
                    <p className="text-sm font-medium">{result.model_version}</p>
                  </div>
                </div>
                <div className="flex justify-center">
                  <Badge className={`text-sm px-4 py-1 ${getEndpointColor(result.endpoint_status)}`}>
                    {result.endpoint_status}
                  </Badge>
                </div>
              </CardContent>
            </Card>
          )}

          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Riwayat Prediksi</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3 max-h-80 overflow-y-auto">
                {history?.items.map((p) => (
                  <div key={p.id} className="flex items-center justify-between rounded-lg border p-3 text-sm">
                    <div>
                      <p className="font-medium">pH {p.predicted_ph.toFixed(2)}</p>
                      <p className="text-xs text-muted-foreground">{p.model_version}</p>
                    </div>
                    <Badge className={getEndpointColor(p.endpoint_status)}>{p.endpoint_status}</Badge>
                  </div>
                ))}
                {!history?.items.length && <p className="text-muted-foreground text-sm">Belum ada prediksi.</p>}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </AppLayout>
  );
}
