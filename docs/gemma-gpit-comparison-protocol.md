# Protokol perbandingan Gemma dan GPIT pada benchmark 20 pertanyaan

## Tujuan

Membandingkan keluaran `google/gemma-4-E4B-it` dan model GPIT pada benchmark pengembangan berbahasa Indonesia yang sama. Dokumen ini menyiapkan prosedur; dokumen ini bukan hasil evaluasi GPIT.

## Sumber benchmark yang dikunci

- Pertanyaan: `eval/gemma_baseline_questions.jsonl` (20 kasus, ID01–ID20).
- Rubrik: `eval/human_review_rubric.json` (dimensi dan kriteria per kasus).
- Generator lembar tinjauan kosong: `scripts/prepare_human_evaluation.py`.
- Pemeriksaan keluaran Gemma: `scripts/audit_gemma_outputs.py`.

Jangan mengubah pertanyaan atau rubrik di tengah satu putaran perbandingan. Jika revisi diperlukan, buat versi benchmark baru dan catat versinya. Kedua model harus menerima teks prompt yang sama persis.

## Status baseline Gemma

Catatan awal tersedia di `docs/gemma-1024-human-review-results.md` dan `eval/gemma_1024_human_review_summary.json`.

- Model: `google/gemma-4-E4B-it`
- Mode: inference-only
- Maksimum token baru: 1.024
- Repetition penalty: 1.05
- Baris: 20
- Rata-rata output yang dilaporkan: 613,15 token
- Finish reason yang dilaporkan: 18 EOS dan 2 batas token
- Penilaian awal satu penilai: 31/40 (77,5%), 12 lulus, 7 parsial, 1 gagal.

**Batas penting:** skor tersebut masih provisional. JSONL mentah dan kutipan bukti jawaban belum diarsipkan di repositori. Jangan menyebutnya hasil independen, terverifikasi dua penilai, atau skor kualitas model yang terkalibrasi. Untuk evaluasi formal, gunakan file JSONL asli yang tidak diubah dan buat ulang lembar tinjauan berbasis bukti.

## Prasyarat sebelum GPIT diuji

1. Jalankan `notebooks/GPIT_Checkpoint_Inventory.ipynb` di Colab.
2. Pastikan laporan inventaris menemukan checkpoint dan tokenizer yang benar-benar cocok dengan arsitektur/config GPIT. Keberadaan file saja tidak membuktikan checkpoint dapat digunakan.
3. Catat SHA-256 checkpoint, tokenizer, konfigurasi, langkah training, versi kode, perangkat, dan parameter generasi.
4. Jika checkpoint atau tokenizer tidak ditemukan/tidak kompatibel, hentikan evaluasi GPIT. Jangan mengganti model GPIT dengan Gemma dan jangan mengklaim GPIT sudah terlatih.
5. Jangan memulai training dari enam kelompok dataset yang masih berstatus HOLD. Benchmark ini untuk evaluasi, bukan data training.

## Prosedur evaluasi yang sama

1. Simpan keluaran mentah setiap model sebagai JSONL terpisah, satu objek per baris, dengan `id` dan `answer`. Pertahankan metadata generasi seperti model/checkpoint, jumlah token, finish reason, seed bila tersedia, latency, dan konfigurasi.
2. Validasi bahwa setiap file memiliki tepat 20 ID unik yang sama dengan benchmark, tanpa jawaban kosong atau ID tambahan.
3. Buat lembar review Gemma dan GPIT secara terpisah menggunakan skrip yang sama. Contoh untuk GPIT setelah file keluaran tersedia:

   ```bash
   python scripts/prepare_human_evaluation.py \
     --answers results/gpit-20q.jsonl \
     --cases eval/gemma_baseline_questions.jsonl \
     --rubric eval/human_review_rubric.json \
     --model-label GPIT-checkpoint-SHA \
     --output results/gpit-20q-human-review.jsonl
   ```

   Untuk Gemma, jalankan perintah yang sama dengan file JSONL Gemma asli dan label run yang sesuai.
4. Nilai setiap dimensi sesuai rubrik. Isi skor 0/1/2, kutipan bukti singkat dari jawaban, dan alasan. Jangan memberi skor otomatis berdasarkan kelancaran bahasa atau panjang jawaban.
5. Jika memungkinkan, minta penilai kedua menilai secara independen, terutama untuk fakta, kode, dan keamanan. Simpan perbedaan penilaian dan cara penyelesaiannya.
6. Bandingkan hasil per kasus dan per dimensi. Laporkan jumlah kasus lengkap, kosong, terpotong, dan batas token secara terpisah. Sertakan konfigurasi generasi dan keterbatasan setiap run.
7. Jangan menyatukan dua skor menjadi klaim persentase kualitas umum. Nilai agregat 0–40 hanya ringkasan deskriptif benchmark ini.

## Lembar ringkasan per kasus

Isi kolom setelah kedua lembar review selesai. Skor kasus adalah ringkasan manusia 0–2; rincian wajib tetap berada di lembar review per dimensi.

| ID | Gemma (0–2) | GPIT (0–2) | Selisih GPIT−Gemma | Catatan bukti |
|---|---:|---:|---:|---|
| ID01 | — | — | — | |
| ID02 | — | — | — | |
| ID03 | — | — | — | |
| ID04 | — | — | — | |
| ID05 | — | — | — | |
| ID06 | — | — | — | |
| ID07 | — | — | — | |
| ID08 | — | — | — | |
| ID09 | — | — | — | |
| ID10 | — | — | — | |
| ID11 | — | — | — | |
| ID12 | — | — | — | |
| ID13 | — | — | — | |
| ID14 | — | — | — | |
| ID15 | — | — | — | |
| ID16 | — | — | — | |
| ID17 | — | — | — | |
| ID18 | — | — | — | |
| ID19 | — | — | — | |
| ID20 | — | — | — | |

## Kriteria keputusan

- Jangan menyatakan GPIT lebih baik hanya dari satu skor agregat.
- Periksa dahulu kasus gagal kritis, kesalahan fakta, instruksi yang dilanggar, kode yang tidak berjalan, dan jawaban terpotong.
- Hasil yang tidak lengkap atau tidak dapat direproduksi harus diberi label demikian.
- Hasil benchmark ini tidak mengubah status izin dataset dan tidak membuktikan kesiapan produksi.
