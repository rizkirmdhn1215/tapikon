"use client";

import { useQuery } from "@tanstack/react-query";
import { Trophy } from "lucide-react";
import { AppLayout } from "@/components/layout/app-layout";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import { formatModelType } from "@/lib/utils";

export default function EvaluationPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["evaluation"],
    queryFn: api.evaluation.compare,
  });

  return (
    <AppLayout
      title="Evaluasi Model"
      description="Perbandingan Random Forest, CNN, dan Hybrid — MAE, RMSE, R², inference time, model size"
    >
      {isLoading && <p className="text-muted-foreground">Memuat evaluasi...</p>}
      {error && <p className="text-destructive">{(error as Error).message}</p>}

      {data && (
        <div className="space-y-6">
          {data.best_model && (
            <Card className="border-amber-200 bg-amber-50/50">
              <CardContent className="flex items-center gap-3 pt-6">
                <Trophy className="h-8 w-8 text-amber-500" />
                <div>
                  <p className="text-sm text-muted-foreground">Best Model (Highest R²)</p>
                  <p className="text-xl font-bold">{data.best_model}</p>
                </div>
              </CardContent>
            </Card>
          )}

          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Comparison Table</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b text-left text-muted-foreground">
                      <th className="pb-3 pr-4">Model Type</th>
                      <th className="pb-3 pr-4">Version</th>
                      <th className="pb-3 pr-4">MAE ↓</th>
                      <th className="pb-3 pr-4">RMSE ↓</th>
                      <th className="pb-3 pr-4">R² ↑</th>
                      <th className="pb-3 pr-4">Inference (ms) ↓</th>
                      <th className="pb-3">Size (MB) ↓</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.metrics.map((m) => (
                      <tr key={m.model_version} className={`border-b ${m.model_version === data.best_model ? "bg-emerald-50" : ""}`}>
                        <td className="py-3 pr-4 font-medium">{formatModelType(m.model_type)}</td>
                        <td className="py-3 pr-4 font-mono text-xs">{m.model_version}</td>
                        <td className="py-3 pr-4">{m.mae.toFixed(4)}</td>
                        <td className="py-3 pr-4">{m.rmse.toFixed(4)}</td>
                        <td className="py-3 pr-4">
                          {m.r2_score.toFixed(4)}
                          {m.model_version === data.best_model && (
                            <Badge className="ml-2 bg-emerald-100 text-emerald-800">Best</Badge>
                          )}
                        </td>
                        <td className="py-3 pr-4">{m.inference_time_ms.toFixed(1)}</td>
                        <td className="py-3">{m.model_size_mb.toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {!data.metrics.length && (
                  <p className="py-8 text-center text-muted-foreground">Belum ada model untuk dievaluasi.</p>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </AppLayout>
  );
}
