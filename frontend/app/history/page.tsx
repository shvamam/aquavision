"use client";
import { useEffect, useState } from "react";
import Results from "@/components/Results";
import { api, Result } from "@/lib/api";
export default function History() {
  const [rows, setRows] = useState<Result[]>(); const [open, setOpen] = useState<Result>(); const [error, setError] = useState("");
  const fail = (e: Error) => setError(e.message);
  useEffect(() => { api<Result[]>("/api/history").then(setRows).catch(fail); }, []);
  async function remove(id: string) {
    if (!confirm("Hapus analisis ini?")) return;
    try { await api(`/api/history/${id}`, { method: "DELETE" }); setRows(r => r?.filter(x => x.id !== id)); if (open?.id === id) setOpen(undefined); }
    catch (e) { fail(e as Error); }
  }
  return (<>
    <h2>Riwayat</h2>
    {error && <p role="alert" className="text-red-700">{error}</p>}
    {rows?.length === 0 && <p>Belum ada riwayat. Mulai dari halaman Analisis.</p>}
    {!!rows?.length && <div className="card overflow-x-auto"><table className="w-full text-left whitespace-nowrap">
      <thead><tr>{["Nama", "Lingkungan", "Metode", "Area", "Tanggal", "Status", ""].map(h => <th key={h} className="p-2">{h}</th>)}</tr></thead>
      <tbody>{rows.map(r => <tr key={r.id} className="border-t border-navy/10">
        {[r.filename, r.environment, r.method, r.waste_percentage + "%", new Date(r.created_at).toLocaleString("id-ID"), r.status].map((v, i) => <td key={i} className="p-2">{v}</td>)}
        <td className="p-2 space-x-3"><button className="underline" onClick={() => setOpen(r)}>Detail</button><button className="underline text-red-700" onClick={() => remove(r.id)}>Hapus</button></td>
      </tr>)}</tbody></table></div>}
    {open && <Results key={open.id} r={open} />}
  </>);
}
