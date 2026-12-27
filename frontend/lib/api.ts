export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export type Result = { id: string; created_at: string; filename: string; environment: string; method: string;
  color_space: string | null; waste_pixels: number; total_pixels: number; waste_percentage: number;
  region_count: number; processing_time_ms: number; status: string; images: Record<string, string> };
export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(API + path, init).catch(() => { throw new Error("Backend tidak dapat dihubungi. Jalankan uvicorn di port 8000."); });
  if (!r.ok) throw new Error((await r.json().catch(() => null))?.detail?.toString() ?? `Permintaan gagal (${r.status})`);
  return r.status === 204 ? (undefined as T) : r.json();
}
