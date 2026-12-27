# AquaVision (tahap 1: backend)

## Menjalankan (Python 3.11)
    cd backend
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python -m pytest tests
    uvicorn main:app --reload

Uji upload lewat http://localhost:8000/docs

## Batasan
- Otsu dan K-Means adalah heuristik berbasis warna, bukan pengenal sampah. Pantulan, busa, atau tanaman bisa ikut tersegmentasi.
- Jenis lingkungan (river/marine) saat ini hanya disimpan sebagai label.
- U-Net menjawab 503 sampai checkpoint untuk lingkungan terkait tersedia.
- Persentase dihitung pada citra yang sudah di-resize (sisi terpanjang maks. 512 px).

## Frontend (terminal kedua, Node 20+)
    cd frontend
    npm install
    npm run dev        # buka http://localhost:3000

## Evaluasi
Unggah mask biner (putih = sampah) pada hasil analisis: IoU, Dice/F1, Precision, Recall.

## Melatih U-Net (di folder backend)
    python -m datasets.convert --json ann.json --list
    python -m datasets.convert --json ann.json --images FOLDER --out datasets/processed/marine --classes KELAS_SAMPAH...
    python -m models.train --data datasets/processed/marine --environment marine

- Konverter menerima anotasi COCO. Periksa format RiSID, SeaClear, dan TrashCan yang Anda unduh.
- Pilih hanya kelas sampah (bukan hewan, tanaman, atau ROV). Jangan campur dataset tanpa menyamakan kelasnya.
- Val IoU dipakai untuk memilih checkpoint; sisihkan test set terpisah untuk angka yang dilaporkan.
- RLE terkompresi memerlukan `pip install pycocotools`.

## Belum dikerjakan
shadcn/ui, ikon Lucide, halaman evaluasi terpisah. Belum ada model terlatih.
