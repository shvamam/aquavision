"use client";
import { useEffect, useState } from "react";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, Result } from "@/lib/api";
type Stats = { total_images: number; total_regions: number; average_waste_percentage: number; river_count: number; marine_count: number; daily_activity: Record<string, number> };
const average = (rows: Result[], key: "method" | "environment") => [...new Set(rows.map(r => r[key]))].map(name => {
  const g = rows.filter(r => r[key] === name);
  return { name, value: +(g.reduce((a, r) => a + r.waste_percentage, 0) / g.length).toFixed(2) };
});
export default function Dashboard() {
  const [s, setS] = useState<Stats>(); const [rows, setRows] = useState<Result[]>([]); const [error, setError] = useState("");
  useEffect(() => { Promise.all([api<Stats>("/api/statistics"), api<Result[]>("/api/history")]).then(([a, b]) => { setS(a); setRows(b); }).catch(e => setError(e.message)); }, []);
  if (!s) return <p>{error || "Memuat…"}</p>;
  const charts = [["Aktivitas per hari (UTC)", Object.entries(s.daily_activity).map(([name, value]) => ({ name, value })).reverse()],
    ["Rata-rata area per metode (%)", average(rows, "method")], ["Rata-rata area: sungai vs laut (%)", average(rows, "environment")]] as const;
  return (<>
    <h2>Dashboard</h2>
    <div className="grid grid-cols-2 md:grid-cols-5 gap-3">{[["Gambar", s.total_images], ["Region", s.total_regions], ["Rata-rata area", s.average_waste_percentage + "%"], ["Sungai", s.river_count], ["Laut", s.marine_count]].map(([k, v]) => (
      <div key={k} className="card"><p className="text-sm">{k}</p><p className="text-3xl font-bold">{v}</p></div>))}</div>
    <div className="grid md:grid-cols-3 gap-4 mt-4">{charts.map(([title, data]) => <section key={title} className="card"><h3 className="font-semibold mb-3">{title}</h3>
      <ResponsiveContainer width="100%" height={220}><BarChart data={[...data]}><XAxis dataKey="name" /><YAxis width={32} /><Tooltip /><Bar dataKey="value" fill="#0b6fa4" /></BarChart></ResponsiveContainer></section>)}</div>
    <p className="text-sm mt-3">Perbandingan ini dari riwayat, dengan gambar yang bisa berbeda antarkelompok. Ini bukan ukuran akurasi.</p>
  </>);
}
