"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  Beaker,
  Brain,
  Camera,
  FlaskConical,
  LayoutDashboard,
  Settings,
  Target,
} from "lucide-react";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/datasets", label: "Dataset Manager", icon: FlaskConical },
  { href: "/predict", label: "Prediction", icon: Camera },
  { href: "/training", label: "Training", icon: Brain },
  { href: "/models", label: "Models", icon: Beaker },
  { href: "/evaluation", label: "Evaluation", icon: BarChart3 },
  { href: "/endpoint", label: "Endpoint Config", icon: Target },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed inset-y-0 left-0 z-50 w-64 border-r bg-slate-950 text-white">
      <div className="flex h-16 items-center border-b border-slate-800 px-6">
        <FlaskConical className="h-6 w-6 text-emerald-400" />
        <div className="ml-3">
          <p className="text-sm font-bold tracking-wide">PIKON</p>
          <p className="text-[10px] text-slate-400">pH Titration CNN</p>
        </div>
      </div>
      <nav className="flex flex-col gap-1 p-4">
        {navItems.map(({ href, label, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            className={cn(
              "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors",
              pathname === href
                ? "bg-emerald-600 text-white"
                : "text-slate-300 hover:bg-slate-800 hover:text-white"
            )}
          >
            <Icon className="h-4 w-4" />
            {label}
          </Link>
        ))}
      </nav>
      <div className="absolute bottom-0 w-full border-t border-slate-800 p-4">
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Settings className="h-3 w-3" />
          SMA Negeri 5 Payakumbuh
        </div>
      </div>
    </aside>
  );
}
