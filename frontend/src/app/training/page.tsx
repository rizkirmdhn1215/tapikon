"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Play, Square } from "lucide-react";
import { useState } from "react";
import { AppLayout } from "@/components/layout/app-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { api, ModelType } from "@/lib/api";
import { formatModelType } from "@/lib/utils";

export default function TrainingPage() {
  const queryClient = useQueryClient();
  const [config, setConfig] = useState({
    model_type: "CNN" as ModelType,
    epochs: 50,
    batch_size: 32,
    learning_rate: 0.001,
  });
  const [activeTrainingId, setActiveTrainingId] = useState<string | null>(null);

  const { data: history, isLoading } = useQuery({
    queryKey: ["training-history"],
    queryFn: api.training.history,
    refetchInterval: activeTrainingId ? 5000 : false,
  });

  const startMutation = useMutation({
    mutationFn: () => api.training.start(config),
    onSuccess: (data) => {
      setActiveTrainingId(data.training_id);
      queryClient.invalidateQueries({ queryKey: ["training-history"] });
    },
  });

  const stopMutation = useMutation({
    mutationFn: () => {
      if (!activeTrainingId) throw new Error("No active training");
      return api.training.stop(activeTrainingId);
    },
    onSuccess: () => {
      setActiveTrainingId(null);
      queryClient.invalidateQueries({ queryKey: ["training-history"] });
    },
  });

  const running = history?.items.some((t) => t.status === "RUNNING");

  return (
    <AppLayout title="Training Module" description="Latih model Random Forest, CNN, atau Hybrid dengan TensorBoard support">
      <div className="grid gap-8 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Konfigurasi Training</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Model Type</Label>
              <select
                className="mt-1 flex h-10 w-full rounded-md border border-input bg-background px-3 text-sm"
                value={config.model_type}
                onChange={(e) => setConfig({ ...config, model_type: e.target.value as ModelType })}
              >
                <option value="RANDOM_FOREST">Random Forest (Baseline)</option>
                <option value="CNN">CNN Regression</option>
                <option value="HYBRID">Hybrid CNN + Color</option>
              </select>
            </div>
            <div>
              <Label>Epochs</Label>
              <Input type="number" value={config.epochs} onChange={(e) => setConfig({ ...config, epochs: +e.target.value })} />
            </div>
            <div>
              <Label>Batch Size</Label>
              <Input type="number" value={config.batch_size} onChange={(e) => setConfig({ ...config, batch_size: +e.target.value })} />
            </div>
            <div>
              <Label>Learning Rate</Label>
              <Input type="number" step="0.0001" value={config.learning_rate} onChange={(e) => setConfig({ ...config, learning_rate: +e.target.value })} />
            </div>
            <div className="flex gap-2">
              <Button className="flex-1" onClick={() => startMutation.mutate()} disabled={startMutation.isPending || running}>
                <Play className="h-4 w-4" /> Train Model
              </Button>
              <Button variant="destructive" onClick={() => stopMutation.mutate()} disabled={!running}>
                <Square className="h-4 w-4" /> Stop
              </Button>
            </div>
            {startMutation.error && <p className="text-sm text-destructive">{(startMutation.error as Error).message}</p>}
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-lg">Training History</CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading && <p className="text-muted-foreground">Memuat...</p>}
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left text-muted-foreground">
                    <th className="pb-3 pr-4">Model</th>
                    <th className="pb-3 pr-4">Status</th>
                    <th className="pb-3 pr-4">MAE</th>
                    <th className="pb-3 pr-4">RMSE</th>
                    <th className="pb-3 pr-4">R²</th>
                    <th className="pb-3">Tanggal</th>
                  </tr>
                </thead>
                <tbody>
                  {history?.items.map((t) => (
                    <tr key={t.id} className="border-b">
                      <td className="py-3 pr-4">{formatModelType(t.model_type)}</td>
                      <td className="py-3 pr-4">
                        <Badge className={
                          t.status === "COMPLETED" ? "bg-green-100 text-green-800" :
                          t.status === "RUNNING" ? "bg-blue-100 text-blue-800 animate-pulse" :
                          t.status === "FAILED" ? "bg-red-100 text-red-800" : "bg-slate-100"
                        }>{t.status}</Badge>
                      </td>
                      <td className="py-3 pr-4">{t.mae?.toFixed(4) ?? "—"}</td>
                      <td className="py-3 pr-4">{t.rmse?.toFixed(4) ?? "—"}</td>
                      <td className="py-3 pr-4">{t.r2_score?.toFixed(4) ?? "—"}</td>
                      <td className="py-3 text-muted-foreground">{new Date(t.started_at || t.completed_at || "").toLocaleString("id-ID")}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}
