# ***LANGSUNG YANG PASTE DI TERMINAL YANG AKU BOLD SHEV***



A. YANG HARUS TERPASANG

\- Python 3.11 (saat instal di Windows, centang "Add Python to PATH")

\- Node.js versi LTS terbaruZ

\- Internet untuk instalasi pertama (PyTorch berukuran besar)



B. PERSIAPAN

Ekstrak aquavision.zip, lalu buka folder "aquavision".



C. TERMINAL 1: BACKEND

&#x20; **cd backend**

&#x20; **python -m venv .venv**



&#x20; Aktifkan virtual environment:

&#x20;   Windows CMD        : .venv\\Scripts\\activate.bat

&#x20;   Windows PowerShell : .venv\\Scripts\\Activate.ps1

&#x20;   Mac / Linux        : source .venv/bin/activate



&#x20; **pip install -r requirements.txt**

&#x20; **uvicorn main:app --reload**



&#x20; Cek: buka http://localhost:8000/api/health  (harus muncul "status":"ok")

&#x20; Biarkan terminal ini tetap terbuka.



D. TERMINAL 2: FRONTEND (dari folder "aquavision")

&#x20; **cd frontend**

&#x20; **npm install**

&#x20; **npm run dev**



&#x20; Buka: **http://localhost:3000**



E. MENCOBA

1\. Klik "Analisis".

2\. Pilih foto JPG/PNG/WEBP (maks. 10 MB).

3\. Pilih lingkungan dan metode (K-Means atau Otsu).

4\. Klik "Process Image".

U-Net baru bisa dipakai setelah ada checkpoint hasil training di backend/checkpoints/.



F. MENJALANKAN LAGI DI LAIN WAKTU

&#x20; Terminal 1: cd backend, aktifkan .venv, lalu: uvicorn main:app --reload

&#x20; Terminal 2: cd frontend, lalu: npm run dev



G. JIKA ADA MASALAH

\- "python" tidak dikenali: coba "py -3.11" (Windows) atau "python3.11".

\- PowerShell menolak aktivasi: pakai CMD.

\- "Backend tidak dapat dihubungi": pastikan Terminal 1 masih jalan.

\- Buka frontend lewat localhost:3000, bukan 127.0.0.1 atau port lain

&#x20; (backend hanya mengizinkan alamat tersebut).

\- Port 3000 atau 8000 terpakai: tutup program yang memakainya.



