"use client";
import { useState } from "react";
import { api, API, Result } from "@/lib/api";
const labels = { original: "Asli", preprocessed: "Preprocessing", mask: "Mask segmentasi", overlay: "Overlay" };
export default function Results({ r }: { r: Result }) {
  const [scores, setScores] = useState<Record<string, number | null>>();
  const [error, setError] = useState("");
  async function evaluate(file?: File) {
    if (!file) return;
    const body = new FormData(); body.append("ground_truth", file);
    setError("");
    try { setScores(await api(`/api/evaluate/${r.id}`, { method: "POST", body })); }
    catch (e) { setError((e as Error).message); }
  }
  const info = { "Piksel sampah (kandidat)": r.waste_pixels, "Total piksel": r.total_pixels, "Area": r.waste_percentage + "%",
    "Jumlah region": r.region_count, "Waktu": r.processing_time_ms + " ms", "Metode": r.method + (r.color_space ? ` (${r.color_space})` : "") };
  return (<section className="space-y-4 mt-6">
    <div className="grid sm:grid-cols-2 gap-4">{Object.entries(labels).map(([k, label]) => (
      <figure key={k} className="card"><figcaption className="mb-2 font-semibold">{label}</figcaption>
        <img src={API + r.images[k]} alt={label} className="w-full rounded-lg" /></figure>))}</div>
    <dl className="card grid grid-cols-2 md:grid-cols-6 gap-3">{Object.entries(info).map(([k, v]) => (
      <div key={k}><dt className="text-sm">{k}</dt><dd className="text-xl font-bold">{v}</dd></div>))}</dl>
    <div className="card"><label>Evaluasi: unggah ground-truth mask (putih = sampah)
      <input type="file" accept="image/png" className="field" onChange={e => evaluate(e.target.files?.[0])} /></label>
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {scores && <p className="mt-3 flex flex-wrap gap-5">{Object.entries(scores).map(([k, v]) => <b key={k}>{k.toUpperCase()}: {v ?? "tidak terdefinisi"}</b>)}</p>}
    </div>
  </section>);
}
