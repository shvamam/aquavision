import "./globals.css";
import Link from "next/link";
export const metadata = { title: "AquaVision", description: "Segmentasi sampah pada citra sungai dan laut" };
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id"><body>
      <nav className="bg-navy text-white flex flex-wrap gap-5 items-center px-5 py-4">
        <Link href="/" className="font-bold text-xl mr-auto">≋ AquaVision</Link>
        <Link href="/analyze">Analisis</Link><Link href="/dashboard">Dashboard</Link><Link href="/history">Riwayat</Link>
      </nav>
      <main className="max-w-6xl mx-auto p-5">{children}</main>
      <footer className="text-center text-sm p-8">AquaVision, proyek UAS Computer Vision dan Analisis Citra</footer>
    </body></html>
  );
}
