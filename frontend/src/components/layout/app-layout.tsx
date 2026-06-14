import { Sidebar } from "@/components/layout/sidebar";

export function AppLayout({ children, title, description }: {
  children: React.ReactNode;
  title: string;
  description?: string;
}) {
  return (
    <div className="min-h-screen bg-slate-50">
      <Sidebar />
      <main className="pl-64">
        <header className="border-b bg-white px-8 py-6">
          <h1 className="text-2xl font-bold text-slate-900">{title}</h1>
          {description && <p className="mt-1 text-sm text-slate-500">{description}</p>}
        </header>
        <div className="p-8">{children}</div>
      </main>
    </div>
  );
}
