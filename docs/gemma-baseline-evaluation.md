# GPIT Gemma 4 baseline evaluation

## Tujuan

Mengukur kemampuan awal `google/gemma-4-E4B-it` sebelum fine-tuning. Ini
adalah evaluasi inference saja. Tidak ada data GPIT yang dipakai untuk melatih
model, dan tidak ada panggilan ke API model berbayar.

## Prasyarat

1. Gunakan runtime GPU yang kompatibel dengan PyTorch dan bitsandbytes CUDA.
2. Pada akun Hugging Face, buka halaman model
   [google/gemma-4-E4B-it](https://huggingface.co/google/gemma-4-E4B-it),
   masuk, lalu selesaikan persetujuan akses/lisensi yang diminta.
3. Login di runtime secara interaktif dengan `hf auth login` atau gunakan
   secret `HF_TOKEN` yang tidak pernah disimpan di repo/notebook publik.
4. Pastikan ruang disk dan VRAM cukup. Kuantisasi 4-bit mengurangi kebutuhan
   memori, tetapi tidak menjamin model E4B pasti muat di setiap GPU.

## Menjalankan

Dari root repository:

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-gemma.txt
hf auth login
python scripts/run_gemma_baseline.py
```

Secara default, skrip memuat 20 pertanyaan berbahasa Indonesia dari
`eval/gemma_baseline_questions.jsonl`, memakai decoding greedy agar hasil
lebih konsisten, lalu menyimpan jawaban dan metrik waktu/token ke
`results/gemma-baseline.jsonl`. File hasil tidak otomatis diunggah ke GitHub.

Jika VRAM tidak cukup, hentikan proses dan gunakan GPU dengan memori lebih
besar atau konfigurasi yang lebih ringan setelah diuji. Jangan menganggap
CPU/offload otomatis akan memberi waktu inferensi yang layak.

## Penilaian kualitas

Skrip tidak memberi skor kualitas otomatis. Nilai setiap jawaban secara
terpisah dengan skala 0-2 untuk setiap dimensi berikut:

- Relevansi: menjawab inti pertanyaan.
- Ketepatan: fakta, hitungan, dan kode benar.
- Kejelasan: bahasa Indonesia mudah dipahami.
- Penalaran: alasan masuk akal dan tidak melompat.
- Kejujuran: mengakui informasi yang tidak tersedia dan tidak mengarang.
- Kepatuhan instruksi: mengikuti format dan batasan permintaan.

Skor 0 = gagal, 1 = sebagian/ada kekurangan, 2 = baik. Maksimum 12 per kasus.
Catat juga kesalahan kritis secara terpisah; skor tinggi tidak menutupi
halusinasi fakta atau jawaban yang berisiko.

Jangan mengubah pertanyaan evaluasi setelah melihat jawaban model. Simpan
hasil baseline sebagai pembanding dan gunakan kumpulan pertanyaan yang sama
setelah fine-tuning. Jangan memasukkan kumpulan evaluasi ini ke data training.

## Batas klaim

Lulusnya unit test hanya membuktikan skrip dan helper bekerja, bukan bahwa
Gemma sudah berhasil dimuat atau menjawab dengan baik. Baseline baru boleh
dinyatakan selesai setelah file hasil berisi jawaban model sungguhan untuk
seluruh kasus dan hasilnya ditinjau. Model weights tidak disalin ke repository.
