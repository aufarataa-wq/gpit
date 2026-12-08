# GPIT — Kandidat Sumber Korpus Bahasa Indonesia (Inventaris Awal)

Tanggal pemeriksaan: 2026-12-08  
Status dokumen: penapisan awal berbasis halaman publik, bukan persetujuan hukum.  
Status semua kandidat: **HOLD / belum boleh masuk pelatihan**.

## Aturan keputusan

1. Label lisensi pada kartu dataset bukan bukti tunggal bahwa seluruh teks di dalamnya memiliki lisensi yang sama.
2. Periksa lisensi pada sumber asal, hak penerbit/penulis/penerjemah, cakupan izin untuk pelatihan model, dan hak distribusi checkpoint.
3. Catat URL sumber, versi/commit, tanggal pengambilan, identitas record, hash, dan atribusi per record jika tersedia.
4. Jangan mengunduh atau memasukkan kandidat ke direktori pelatihan sebelum tinjauan hak dan kualitas selesai. Jika perlu inspeksi, gunakan area karantina/review saja.
5. Keputusan akhir penggunaan dataset harus ditinjau orang dewasa yang kompeten dan, bila diperlukan, penasihat hukum. Audit otomatis bukan izin hukum.

## Ringkasan kandidat

| Kandidat | Informasi publik yang ditemukan | Nilai awal | Risiko / pekerjaan yang belum selesai | Status |
|---|---|---|---|---|
| Indo-Bloom BSE RAW Corpus — https://huggingface.co/datasets/Firmansyah-Ibrahim/indo-bloom-raw-bse | Kartu dataset menyatakan CC BY 4.0, 1.825 potongan, sekitar 292.000 kata, empat mata pelajaran SMA, serta kolom nama file dan rentang halaman sumber. | Kandidat yang menarik untuk teks pendidikan Indonesia dan memiliki petunjuk provenance per potongan. | Verifikasi lisensi pada setiap buku BSE dan versi sumber primer; pastikan CC BY 4.0 benar-benar berlaku untuk semua buku/teks, bukan hanya klaim dataset turunan. Minta konfirmasi pemegang hak/penerbit bila cakupan tidak eksplisit. Dataset kecil dan domain terbatas. | HOLD |
| HistoriKorpus — https://github.com/histori-id/historikorpus dan https://doi.org/10.17632/b6p3jgdx83.2 | Repo menyebut lisensi CC BY 4.0 untuk transkripsi/OCR; 1.508 artikel, 5.383 pasangan excerpt, 100 halaman dari enam judul surat kabar, sekitar 285 ribu token. Sumber scan disebut Khastara/Perpusnas. | Lisensi teks dinyatakan terpisah dari scan; provenance sumber institusional dijelaskan. | 285 ribu token bukan kata dan tidak cukup sendiri untuk target 1 juta kata. Baseline WER 34,22% menandakan noise OCR yang perlu disaring. Verifikasi apakah CC BY 4.0 mencakup seluruh transkripsi dan hak adaptasi/pelatihan serta apakah semua judul/halaman punya status hak yang sesuai. | HOLD |
| Cleanesia — https://huggingface.co/datasets/ripkiiiii/cleanesia | Kartu dataset menyatakan CC0-1.0, 70.587 dokumen, sekitar 36.468.751 kata; sumber yang disebut mencakup Wikipedia ID, CulturaX ID, JDIH, dan PRENA. | Secara volume berpotensi melewati target 1 juta kata. | **Jangan anggap CC0 pada kartu dataset menyelesaikan hak semua sumber.** Komposisi sumber campuran memerlukan audit record-level: hak konten Wikipedia, upstream CulturaX/mC4/OSCAR, dokumen JDIH, dan materi PRENA termasuk sintetis. Perlu manifest, URL sumber, pemetaan lisensi per record, eksklusi konten pihak ketiga, dan bukti kewenangan penerbit untuk menerapkan CC0. | HOLD — risiko provenance tinggi |
| Bahasa Indonesia Wikipedia extracts (rights-cleared subset) — https://huggingface.co/datasets/apricitea/bahasa-indonesia-corpus | Kartu menyebut 2.700 record, sekitar 198.172 token estimasi, lisensi CC BY-SA 4.0, serta source_url dan source_revision_id per record. Kartu mengecualikan teks berita dan record Wikipedia lama tanpa provenance. | Atribusi per record dan pengecualian konten tanpa provenance dijelaskan dengan baik. | CC BY-SA 4.0 membawa kewajiban atribusi dan share-alike yang perlu ditinjau untuk pipeline model/checkpoint. Angka token adalah estimasi, bukan pengukuran tokenizer; volumenya kecil. Verifikasi implementasi atribusi dan kewajiban share-alike untuk penggunaan yang direncanakan. | HOLD |

## Prioritas pemeriksaan berikutnya

1. **Indo-Bloom BSE RAW**: minta atau periksa bukti lisensi primer untuk setiap buku, daftar judul/edisi, dan ketentuan penggunaan ulang. Angka sekitar 292 ribu kata berasal dari kartu dataset dan perlu dihitung ulang dari file versi yang dipatok.
2. **HistoriKorpus**: periksa lisensi transkripsi pada rilis Mendeley Data V2, daftar halaman/judul, atribusi, dan kualitas teks. Jangan memakai scan PDF sebagai sumber teks pelatihan tanpa penilaian hak yang terpisah.
3. **Cleanesia**: minta manifest lengkap dengan sumber dan lisensi pada tingkat record serta bukti dasar CC0. Jika pemetaan tidak tersedia, keluarkan sumber yang haknya tidak jelas; jangan mengandalkan label CC0 keseluruhan.
4. **Wikipedia subset**: tinjau syarat CC BY-SA 4.0 bersama peninjau dewasa dan dokumentasikan bagaimana atribusi/share-alike akan dipenuhi; kandidat ini bukan jalan pintas untuk menghindari pemeriksaan lisensi.

## Perhitungan target korpus

- Target awal GPIT: minimal 1.000.000 kata terukur dari teks yang lolos pemeriksaan.
- BSE RAW menyatakan sekitar 292.000 kata, tetapi belum diverifikasi dari file.
- HistoriKorpus melaporkan sekitar 285.000 token, sehingga tidak boleh dijumlahkan sebagai 285.000 kata.
- Wikipedia subset melaporkan sekitar 198.172 token estimasi, bukan kata terukur.
- Cleanesia mengklaim sekitar 36.468.751 kata, tetapi tidak dapat dihitung sebagai korpus layak pakai sebelum audit provenance dan lisensi per sumber/record.
- Jangan menjumlahkan angka kata dan token atau menghitung kandidat HOLD sebagai korpus siap latih.

## Bukti publik yang diperiksa

- Cleanesia dataset card: https://huggingface.co/datasets/ripkiiiii/cleanesia
- HistoriKorpus repository/README: https://github.com/histori-id/historikorpus
- HistoriKorpus Mendeley Data V2: https://data.mendeley.com/datasets/b6p3jgdx83/2
- Indo-Bloom BSE RAW dataset card: https://huggingface.co/datasets/Firmansyah-Ibrahim/indo-bloom-bse-raw
- Wikipedia Indonesian rights-cleared subset card: https://huggingface.co/datasets/apricitea/bahasa-indonesia-corpus

## Kesimpulan

Belum ada kandidat yang dapat dinaikkan ke APPROVED berdasarkan pemeriksaan awal ini. Indo-Bloom BSE RAW dan HistoriKorpus layak diperiksa lebih lanjut karena metadata sumber dan lisensi dinyatakan secara spesifik, tetapi tetap memerlukan verifikasi sumber primer. Cleanesia memiliki volume besar namun membutuhkan audit provenance yang jauh lebih ketat. Wikipedia subset memiliki provenance per record yang baik, tetapi kewajiban CC BY-SA harus dinilai sebelum digunakan.

Tidak ada data yang diunduh, dipartisi, atau digunakan untuk training dalam tahap ini. Semua sumber tetap HOLD.