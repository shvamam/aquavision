import Link from "next/link";
const blocks = [
  ["Fitur utama", ["Segmentasi Otsu dan K-Means", "Mask dan overlay berdampingan", "Evaluasi dengan ground truth", "Riwayat dan statistik"]],
  ["Cara kerja", ["1. Unggah foto sungai atau laut", "2. Gambar diproses dengan CLAHE dan blur", "3. Piksel dipisahkan menjadi mask", "4. Luas area kandidat sampah dihitung"]],
  ["Teknologi", ["Next.js dan TypeScript", "FastAPI", "OpenCV dan scikit-learn", "SQLite"]],
] as const;
export default function Home() {
  return (<>
    <section className="grid md:grid-cols-2 gap-8 items-center py-10">
      <div>
        <h1 className="text-5xl leading-tight">Detect. Segment. Protect Our Waters.</h1>
        <p className="my-6 text-lg">Unggah foto perairan dan lihat area yang diduga sampah, piksel demi piksel.</p>
        <Link href="/analyze" className="btn">Start Analysis</Link>
      </div>
      <figure>
        <svg viewBox="0 0 400 300" className="rounded-3xl w-full" role="img" aria-label="Ilustrasi sampah di air dengan garis segmentasi">
          <rect width="400" height="300" fill="#0b6fa4" />
          <path d="M0 110q50-25 100 0t100 0t100 0t100 0V300H0z" fill="#082a4a" />
          <g fill="#e8eef2" stroke="#22d3ee" strokeWidth="4" strokeDasharray="8 5">
            <rect x="70" y="86" width="34" height="78" rx="12" transform="rotate(65 87 125)" />
            <path d="M245 90l55 12-8 48-30-14-27 9z" />
            <circle cx="190" cy="225" r="24" />
          </g>
        </svg>
        <figcaption className="text-sm mt-2">Ilustrasi sungai dan laut, bukan hasil model.</figcaption>
      </figure>
    </section>
    <div className="grid md:grid-cols-3 gap-4">{blocks.map(([title, items]) => (
      <section key={title} className="card"><h2>{title}</h2><ul className="space-y-2">{items.map(i => <li key={i}>{i}</li>)}</ul></section>
    ))}</div>
  </>);
}
