"use client";

import { useQuery } from "@tanstack/react-query";
import { Activity, Database, FlaskConical, TrendingUp } from "lucide-react";
import { AppLayout } from "@/components/layout/app-layout";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import { formatModelType } from "@/lib/utils";

function StatCard({ title, value, icon: Icon, subtitle }: {
  title: string;
  value: string | number;
  icon: React.ElementType;
  subtitle?: string;
}) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">{title}</CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-3xl font-bold">{value}</div>
        {subtitle && <p className="text-xs text-muted-foreground mt-1">{subtitle}</p>}
      </CardContent>
    </Card>
  );
}

export default function DashboardPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["dashboard-stats"],
    queryFn: api.dashboard.stats,
    refetchInterval: 30_000,
  });

  return (
    <AppLayout
      title="Dashboard"
      description="Ringkasan sistem estimasi pH dan deteksi titik akhir titrasi asam basa"
    >
      {isLoading && <p className="text-muted-foreground">Memuat data...</p>}
      {error && <p className="text-destructive">Gagal memuat dashboard: {(error as Error).message}</p>}

      {data && (
        <div className="space-y-8">
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            <StatCard title="Total Dataset" value={data.total_dataset} icon={Database} subtitle="Gambar terlabel" />
            <StatCard title="Total Prediksi" value={data.total_predictions} icon={Activity} subtitle="Riwayat analisis" />
            <StatCard title="Total Model" value={data.total_models} icon={FlaskConical} subtitle="Versi tersimpan" />
            <StatCard
              title="Best R² Score"
              value={data.best_accuracy != null ? data.best_accuracy.toFixed(4) : "—"}
              icon={TrendingUp}
              subtitle="Akurasi terbaik"
            />
          </div>

          {data.latest_training && (
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Pelatihan Terakhir</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex flex-wrap gap-4 items-center">
                  <Badge variant="outline">{formatModelType(data.latest_training.model_type)}</Badge>
                  <Badge className={
                    data.latest_training.status === "COMPLETED" ? "bg-green-100 text-green-800 border-green-200" :
                    data.latest_training.status === "RUNNING" ? "bg-blue-100 text-blue-800 border-blue-200" :
                    "bg-slate-100 text-slate-800"
                  }>
                    {data.latest_training.status}
                  </Badge>
                  {data.latest_training.mae != null && (
                    <span className="text-sm text-muted-foreground">MAE: {data.latest_training.mae.toFixed(4)}</span>
                  )}
                  {data.latest_training.rmse != null && (
                    <span className="text-sm text-muted-foreground">RMSE: {data.latest_training.rmse.toFixed(4)}</span>
                  )}
                  {data.latest_training.r2_score != null && (
                    <span className="text-sm text-muted-foreground">R²: {data.latest_training.r2_score.toFixed(4)}</span>
                  )}
                </div>
              </CardContent>
            </Card>
          )}

          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Tentang Penelitian</CardTitle>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground leading-relaxed">
              Sistem ini mengimplementasikan tiga model machine learning — Random Forest (fitur warna RGB+HSV+LAB),
              CNN (regresi gambar 224×224), dan Hybrid (CNN + fitur warna) — untuk estimasi nilai pH dan deteksi
              titik akhir titrasi asam basa berdasarkan perubahan warna indikator pada SMA Negeri 5 Payakumbuh.
            </CardContent>
          </Card>
        </div>
      )}
    </AppLayout>
  );
}
