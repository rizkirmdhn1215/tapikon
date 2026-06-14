import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatModelType(type: string): string {
  return type.replace(/_/g, " ");
}

export function getEndpointColor(status: string): string {
  switch (status) {
    case "Endpoint Reached":
      return "text-green-600 bg-green-50 border-green-200";
    case "Approaching Endpoint":
      return "text-amber-600 bg-amber-50 border-amber-200";
    case "Over Titrated":
      return "text-red-600 bg-red-50 border-red-200";
    default:
      return "text-blue-600 bg-blue-50 border-blue-200";
  }
}
