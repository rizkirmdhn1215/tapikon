"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle } from "lucide-react";
import { AppLayout } from "@/components/layout/app-layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import { formatModelType } from "@/lib/utils";

export default function ModelsPage() {
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["models"],
    queryFn: api.models.list,
  });

  const activateMutation = useMutation({
    mutationFn: api.models.activate,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["models"] }),
  });

  return (
    <AppLayout title="Model Versions" description="Kelola versi model dan model versioning untuk penelitian">
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Daftar Model ({data?.length ?? 0})</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading && <p className="text-muted-foreground">Memuat...</p>}
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b text-left text-muted-foreground">
                  <th className="pb-3 pr-4">Version</th>
                  <th className="pb-3 pr-4">Type</th>
                  <th className="pb-3 pr-4">MAE</th>
                  <th className="pb-3 pr-4">RMSE</th>
                  <th className="pb-3 pr-4">R²</th>
                  <th className="pb-3 pr-4">Size (MB)</th>
                  <th className="pb-3 pr-4">Inference (ms)</th>
                  <th className="pb-3 pr-4">Status</th>
                  <th className="pb-3">Aksi</th>
                </tr>
              </thead>
              <tbody>
                {data?.map((m) => (
                  <tr key={m.id} className="border-b">
                    <td className="py-3 pr-4 font-mono text-xs">{m.version}</td>
                    <td className="py-3 pr-4">{formatModelType(m.model_type)}</td>
                    <td className="py-3 pr-4">{m.mae?.toFixed(4) ?? "—"}</td>
                    <td className="py-3 pr-4">{m.rmse?.toFixed(4) ?? "—"}</td>
                    <td className="py-3 pr-4">{m.r2_score?.toFixed(4) ?? "—"}</td>
                    <td className="py-3 pr-4">{m.model_size_mb?.toFixed(2) ?? "—"}</td>
                    <td className="py-3 pr-4">{m.inference_ms?.toFixed(1) ?? "—"}</td>
                    <td className="py-3 pr-4">
                      {m.is_active ? (
                        <Badge className="bg-emerald-100 text-emerald-800"><CheckCircle className="h-3 w-3 mr-1" /> Active</Badge>
                      ) : (
                        <Badge variant="outline">Inactive</Badge>
                      )}
                    </td>
                    <td className="py-3">
                      {!m.is_active && (
                        <Button size="sm" variant="outline" onClick={() => activateMutation.mutate(m.id)}>
                          Activate
                        </Button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!isLoading && !data?.length && (
              <p className="py-8 text-center text-muted-foreground">Belum ada model. Latih model terlebih dahulu.</p>
            )}
          </div>
        </CardContent>
      </Card>
    </AppLayout>
  );
}
