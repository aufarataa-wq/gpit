# GPIT — Verifikasi Lanjutan Kandidat Korpus (BSE RAW dan HistoriKorpus)

Tanggal pemeriksaan: 8 Desember 2026  
Status: pemeriksaan metadata dan bukti publik. Bukan pendapat hukum.  
Keputusan: kedua kandidat tetap **HOLD**. Tidak ada data yang diunduh atau dipakai untuk pelatihan.

## 1. Indo-Bloom BSE RAW

Sumber:
- Dataset: https://huggingface.co/datasets/Firmansyah-Ibrahim/indo-bloom-raw-bse
- Dataset card: https://huggingface.co/datasets/Firmansyah-Ibrahim/indo-bloom-raw-bse/blob/main/README.md
- Revisi dataset yang diperiksa: `c81228cece4cec1502e460eadaa4c369b53005d2`
- File data yang tercantum: `IndoBloom_Master_RAW_BSE_Corpus.csv` (4,560,859 bytes; object SHA `f0173acf0762d2836e8ac3be1be750c28d132692`)
- Struktur Dataset Viewer: 1.825 baris, 13 kolom, satu split `train`.

### Fakta yang dapat diverifikasi dari metadata publik

- Kartu dataset menandai lisensi CC BY 4.0.
- Kartu menyatakan teks berasal dari Buku Sekolah Elektronik (BSE) Kemdikbudristek dan menyatakan lisensi sumber CC BY 4.0.
- Kartu mengklaim sekitar 292.000 kata.
- Metadata baris menyediakan `source_file`, `page_range`, `word_count`, `context`, dan `context_raw`.
- Kartu menyebut empat mata pelajaran dalam bagian daftar buku (Sejarah, Geografi, Biologi, Sosiologi), tetapi bagian daftar lain di bawah menyebut hanya Sejarah dan Geografi. Daftar buku/edisi yang tepat belum konsisten.
- Dataset Viewer tidak menyediakan bukti independen tentang lisensi buku primer atau identitas pemegang hak. Permintaan statistik kolom juga gagal pada layanan viewer saat pemeriksaan ini.

### Penilaian dan hal yang harus diklarifikasi

Label CC BY 4.0 pada dataset turunan adalah bukti klaim penerbit dataset, bukan bukti final bahwa setiap buku sumber dan setiap potongan dapat dilisensikan ulang dengan cakupan yang sama.

Sebelum dipertimbangkan untuk GPIT, perlu:
1. Daftar judul lengkap, penulis, edisi, tahun, ISBN, penerbit, dan URL PDF resmi untuk setiap buku yang benar-benar dipakai.
2. Salinan atau arsip halaman lisensi/ketentuan pada sumber primer untuk setiap buku, bukan hanya pernyataan umum di dataset card.
3. Pemetaan `source_file` dan `page_range` ke judul/edisi dan lisensi primer.
4. Konfirmasi apakah semua teks pada `context` dan `context_raw` berasal hanya dari buku yang terdaftar dan tidak memuat gambar, kutipan, atau materi pihak ketiga yang dikecualikan.
5. Penjelasan atas perbedaan daftar mata pelajaran (empat subjek vs dua subjek) dan rekonsiliasi angka kata dengan penghitungan ulang pada file yang dipatok.
6. Penjelasan atribusi yang disarankan untuk teks turunan dan rencana pencatatan atribusi GPIT.

### Draf pertanyaan untuk peninjau dewasa / pemilik dataset

- Mohon berikan daftar judul, edisi, ISBN, URL sumber resmi, dan bukti lisensi CC BY 4.0 untuk masing-masing buku BSE yang masuk ke rilis Raw v1.0.
- Apakah semua 1.825 potongan dapat dipetakan ke judul dan rentang halaman tertentu? Mohon berikan manifest pemetaan per record.
- Apakah ada konten pihak ketiga atau pengecualian hak cipta di dalam PDF atau potongan teks?
- Mohon jelaskan mengapa bagian daftar buku menyebut empat mata pelajaran, sedangkan bagian lain hanya menyebut dua.
- Apakah CC BY 4.0 yang dinyatakan mencakup penggunaan teks untuk pretraining dan supervised fine-tuning LLM, penyimpanan checkpoint, dan distribusi checkpoint? Mohon jelaskan dasar kewenangan dan atribusi yang diharapkan. Pertanyaan ini meminta klarifikasi, bukan mengasumsikan bahwa lisensi teks otomatis menjawab semua isu model.

Kontak publik yang dicantumkan pada dataset card adalah Firmansyah Ibrahim (Universitas Negeri Malang). Karena ini komunikasi mengenai hak penggunaan, orang dewasa yang mendampingi harus meninjau dan mengirim pertanyaan.

## 2. HistoriKorpus

Sumber:
- Mendeley Data V2: https://data.mendeley.com/datasets/b6p3jgdx83/2
- GitHub: https://github.com/histori-id/historikorpus
- Contoh halaman koleksi Khastara/Perpusnas yang menampilkan ketentuan akses: https://khastara.perpusnas.go.id/koleksi-digital/detail/?catId=2695203
- Versi Mendeley yang diperiksa: V2, DOI `10.17632/b6p3jgdx83.2`.

### Fakta yang dapat diverifikasi dari sumber publik

- Mendeley V2 menyatakan 1.508 artikel dan 5.383 excerpt, sekitar 285.366 token dan 1.944.940 karakter.
- Mendeley menyatakan transkripsi dan OCR data berlisensi CC BY 4.0.
- Mendeley menyatakan PDF dan gambar surat kabar dalam ZIP berstatus Public Domain Mark 1.0.
- README GitHub juga menyatakan transkripsi/OCR CC BY 4.0 dan PDF/gambar PDM 1.0.
- README menyebut sumber scan berasal dari Khastara, repositori digital Perpusnas.
- Halaman item Khastara yang diperiksa menyatakan citra digital koleksi langka/naskah yang disediakan Perpusnas berada di bawah CC BY-NC-ND 4.0, dengan atribusi wajib, penggunaan nonkomersial, dan larangan adaptasi/karya turunan. Ketentuan tersebut secara eksplisit berlaku pada citra digital di halaman yang diperiksa.

### Konflik provenance/lisensi yang belum terselesaikan

Ada perbedaan material antara:
- pernyataan HistoriKorpus bahwa source newspaper PDFs/images berstatus PDM 1.0; dan
- pernyataan pada halaman item Khastara/Perpusnas yang diperiksa bahwa citra digital tertentu berlisensi CC BY-NC-ND 4.0.

Belum terbukti apakah halaman Khastara yang diperiksa termasuk salah satu dari 101 halaman sumber HistoriKorpus. Karena itu, temuan ini tidak membuktikan bahwa semua materi HistoriKorpus terkena lisensi NC-ND. Namun, ia menunjukkan bahwa klaim PDM harus diverifikasi terhadap setiap item/scan yang benar-benar digunakan.

Lebih jauh, walaupun transkripsi diberi CC BY 4.0 oleh pembuat dataset, belum ada bukti publik yang cukup dalam pemeriksaan ini untuk menyelesaikan apakah pembuat dataset memiliki hak untuk menerbitkan ulang seluruh transkripsi sebagai CC BY 4.0 apabila teks tersebut merupakan adaptasi dari sumber yang memiliki pembatasan NC-ND. Penilaian ini memerlukan dokumen sumber dan/atau izin tertulis dari pihak yang berwenang.

### Penilaian dan hal yang harus diklarifikasi

1. Berikan daftar lengkap 101 halaman sumber: judul surat kabar, tanggal/edisi, nomor halaman, URL Khastara, dan ID koleksi/item Perpusnas.
2. Untuk setiap item, berikan bukti lisensi yang tampil pada tanggal pengambilan atau izin tertulis yang berlaku.
3. Jelaskan dasar penetapan PDM 1.0 pada scan jika halaman/item Khastara menyatakan CC BY-NC-ND 4.0.
4. Jelaskan siapa pemegang hak atas transkripsi manual dan OCR, serta dasar kewenangan untuk melisensikan transkripsi di bawah CC BY 4.0.
5. Jelaskan apakah transkripsi mengandung adaptasi/reproduksi substansial dari konten surat kabar dan bagaimana batasan lisensi sumber ditangani.
6. Konfirmasikan secara eksplisit apakah penggunaan untuk pretraining/SFT, penyimpanan checkpoint, dan distribusi checkpoint termasuk penggunaan yang diizinkan; sertakan dasar izin dari pemegang hak yang relevan.
7. Jika hak tidak dapat dibuktikan untuk item tertentu, sediakan daftar eksklusi agar item tersebut dapat dikeluarkan sepenuhnya.

### Draf pertanyaan untuk peninjau dewasa / pembuat HistoriKorpus dan Perpusnas

- Mohon berikan manifest 101 halaman sumber beserta URL/ID item Khastara dan bukti lisensi per item.
- README dan Mendeley menyebut PDM 1.0 untuk PDF/gambar, sedangkan halaman Khastara yang kami periksa menyebut CC BY-NC-ND 4.0 untuk citra digital koleksi. Apakah item yang digunakan HistoriKorpus termasuk dalam cakupan halaman berlisensi tersebut? Jika tidak, mohon berikan bukti lisensi/izin yang berlaku untuk masing-masing item.
- Siapa pemegang hak atas transkripsi manual dan OCR, dan atas dasar apa seluruh transkripsi dapat dirilis di bawah CC BY 4.0?
- Apakah izin tersebut mencakup pelatihan LLM, modifikasi/pemrosesan teks, penyimpanan checkpoint, serta distribusi checkpoint? Mohon lampirkan izin tertulis atau dasar hak yang dapat diverifikasi.
- Jika ada item yang tidak memiliki izin yang sesuai, mohon berikan daftar item yang harus dikecualikan.

Komunikasi mengenai hak koleksi Perpusnas harus ditinjau dan dikirim oleh orang dewasa yang mendampingi. Tidak ada pesan yang dikirim otomatis dalam tahap ini.

## 3. Keputusan GPIT

| Kandidat | Temuan utama | Keputusan |
|---|---|---|
| Indo-Bloom BSE RAW | Lisensi dataset CC BY 4.0 diklaim; identitas buku/edisi dan bukti lisensi primer belum dipetakan per record; metadata daftar buku tidak konsisten. | HOLD |
| HistoriKorpus V2 | Transkripsi diklaim CC BY 4.0; scan dinyatakan PDM 1.0, tetapi contoh halaman Khastara/Perpusnas menyatakan CC BY-NC-ND 4.0; pemetaan item belum tersedia. | HOLD |

**Tidak ada persetujuan hukum, tidak ada pengunduhan data, tidak ada partisi data, dan tidak ada pelatihan.** Kandidat hanya dapat dipertimbangkan kembali setelah bukti primer/izin dan tinjauan manusia tersedia.

## 4. Sumber bukti

- Indo-Bloom BSE RAW dataset card: https://huggingface.co/datasets/Firmansyah-Ibrahim/indo-bloom-raw-bse
- HistoriKorpus Mendeley V2: https://data.mendeley.com/datasets/b6p3jgdx83/2
- HistoriKorpus GitHub README: https://github.com/histori-id/historikorpus
- Khastara/Perpusnas item page with CC BY-NC-ND 4.0 notice: https://khastara.perpusnas.go.id/koleksi-digital/detail/?catId=2695203
- Creative Commons BY 4.0 legal code: https://creativecommons.org/licenses/by/4.0/
- Creative Commons BY-NC-ND 4.0 legal code: https://creativecommons.org/licenses/by-nc-nd/4.0/
