# Audit Tahap Lanjutan: Sumber Pemerintah Resmi untuk Korpus Naratif Bahasa Indonesia

Tanggal pemeriksaan: 2026-12-08  
Status umum: inventarisasi berbasis sumber primer; belum ada sumber yang disetujui untuk pelatihan. Tidak ada pengunduhan massal, ekstraksi korpus, atau pelatihan dalam tahap ini.

## Ringkasan keputusan

Pemeriksaan tahap ini menemukan dua jalur yang layak diteliti lebih lanjut, tetapi belum boleh dimasukkan ke data pelatihan:

1. **Publikasi BPS: kandidat prioritas bersyarat (HOLD).** Ketentuan penggunaan resmi BPS memberi izin luas untuk menyalin, mendistribusikan, dan memanfaatkan/mengekstrak konten kepada pihak ketiga, dengan atribusi. Ini merupakan dasar penggunaan ulang yang jauh lebih jelas daripada sekadar akses gratis. Namun publikasi tertentu dapat mengandung data, tabel, tulisan, gambar, atau materi dari instansi/pihak lain. Publikasi Statistik Indonesia 2025 secara eksplisit mengintegrasikan data dari BPS, instansi pemerintah, dan institusi lain. Karena itu, hak atas setiap komponen dan cakupan pemanfaatan untuk pelatihan model serta distribusi checkpoint tetap perlu diverifikasi.
2. **Satu Data Kementerian Lingkungan Hidup: kandidat prioritas bersyarat (HOLD).** Kebijakan portal secara eksplisit mengizinkan dataset terbuka untuk disalin, dibagikan, dan diolah kembali dengan atribusi kepada kementerian dan unit penghasil data. Namun klasifikasi akses, privasi, hak pihak ketiga, dan ketentuan pada setiap dataset tetap harus diperiksa satu per satu. Portal ini tampaknya lebih kuat untuk data sektoral dan dokumen kajian daripada korpus percakapan umum.
3. **BRIN Publishing: jangan jadikan sumber utama untuk model yang mungkin didistribusikan secara komersial.** Kebijakan buku BRIN memakai CC BY-NC-SA 4.0. Unsur NonCommercial dan ShareAlike menimbulkan batasan penting dan ketidakpastian untuk model/checkpoint turunan atau distribusi. Artikel jurnal BRIN juga dapat memakai lisensi berbeda antarjurnal dan per artikel. Hanya dapat dipertimbangkan setelah pemeriksaan lisensi per karya dan tinjauan manusia.
4. **SIBI/Kemendikdasmen: HOLD.** Pemerintah menyatakan buku dapat dibaca dan diunduh gratis. Pernyataan akses gratis bukan lisensi hak cipta atau izin pelatihan AI. Buku dapat berasal dari penerbit swasta/masyarakat, sehingga tidak boleh disimpulkan sebagai materi bebas pakai.
5. **BMKG: jangan lakukan scraping.** Ketentuan BMKG melarang robot/scraping otomatis pada antarmuka publik. Konten gratis memiliki kewajiban atribusi, sementara pengemasan ulang/integrasi ke aplikasi pihak ketiga atau penggunaan komersial memerlukan izin tertulis resmi. Materi edukasi, infografik, dan kartografi dinyatakan sebagai kekayaan intelektual BMKG.

Kesimpulan operasional: **belum ada sumber baru yang berstatus APPROVED**. BPS dan Satu Data KemenLH menjadi dua jalur prioritas untuk klarifikasi hak dan pemeriksaan sampel secara terbatas. Semua sumber tetap HOLD sampai bukti dan keputusan peninjau manusia tersedia.

## Metode pemeriksaan

- Memeriksa ketentuan penggunaan atau kebijakan lisensi pada domain resmi lembaga.
- Memeriksa contoh halaman publikasi/dataset resmi untuk mengidentifikasi asal konten dan metadata.
- Memisahkan hak akses, hak cipta, izin penggunaan ulang, izin pengambilan otomatis, dan izin pelatihan/distribusi model. Kelima hal tersebut tidak otomatis sama.
- Tidak mengunduh korpus secara massal dan tidak menganggap label open access, gratis, atau dapat diunduh sebagai persetujuan pelatihan.
- Mengutamakan teks naratif berbahasa Indonesia, tetapi tetap menguji apakah konten sebenarnya berupa tabel/angka atau gabungan karya pihak ketiga.

## Temuan per sumber

### A. Badan Pusat Statistik (BPS)

**Sumber primer yang diperiksa**
- Ketentuan penggunaan: https://www.bps.go.id/id/term-of-use
- Contoh publikasi Statistik Indonesia 2025: https://www.bps.go.id/id/publication/2025/02/28/8cfe1a589ad3693396d3db9f/statistik-indonesia-2025.html
- Katalog publikasi BPS 2025: https://www.bps.go.id/id/publication/2026/01/28/f7a8deb4aee950f1d93b3b2f/katalog-publikasi-badan-pusat-statistik-2025.html
- Perpustakaan digital BPS: https://perpustakaan.bps.go.id/digilib/

**Bukti positif**
- Ketentuan BPS menyatakan materi situs, termasuk data/kumpulan data statistik, publikasi, laporan resmi, bagan/grafik, informasi, dokumentasi, dan embedded content tunduk pada hak cipta/hak kepemilikan yang dikendalikan atau dilisensikan oleh pemerintah/BPS/lembaga terkait.
- Ketentuan yang sama memberi penggunaan gratis, global, terus-menerus, non-eksklusif untuk penggunaan data, penyalinan, distribusi/transmisi, serta pemanfaatan konten/layanan untuk pengembangan, pengubahan, atau pengekstraksian kepada pihak ketiga dengan cara apa pun.
- Syarat atribusi cukup konkret: judul konten, tanggal akses, penulis jika ada, dan tautan langsung ke konten asli. Pengguna juga tidak boleh menyiratkan dukungan BPS terhadap proyek pribadi.
- Contoh publikasi Statistik Indonesia 2025 memuat penjelasan teknis dan uraian lintas bidang: geografi/iklim, pemerintahan, sosial-demografi, ekonomi, pertanian, dan pertambangan.

**Risiko dan batasan**
- Publikasi Statistik Indonesia 2025 secara eksplisit menggabungkan data dari BPS, instansi pemerintah, dan institusi lain. Ketentuan umum BPS tidak boleh diasumsikan menyelesaikan hak atas setiap kontribusi pihak ketiga.
- Publikasi statistik dapat didominasi tabel, angka, dan metadata, sehingga jumlah halaman PDF tidak sama dengan jumlah kata naratif yang berguna untuk pretraining.
- Ketentuan BPS belum secara eksplisit menyebut pelatihan model bahasa, pembuatan checkpoint, atau distribusi bobot model. Bahasa izin pengembangan/pengubahan/pengekstraksian cukup luas untuk menjadikan BPS kandidat prioritas, tetapi cakupan khusus ini tetap perlu konfirmasi tertulis.
- BPS dapat mengubah, menghapus, atau menarik konten; provenance dan salinan bukti lisensi harus disimpan untuk setiap item.

**Keputusan**
- Status: HOLD / PRIORITAS KLARIFIKASI.
- Jangan menganggap semua publikasi BPS otomatis lolos. Buat daftar publikasi satu per satu, prioritaskan bagian naratif/penjelasan metodologi yang ditulis BPS, dan tandai konten dari lembaga lain.
- Sebelum intake, minta konfirmasi tertulis apakah ketentuan penggunaan tersebut mencakup penggunaan teks untuk pretraining/SFT LLM, penyimpanan checkpoint, dan distribusi checkpoint (termasuk kemungkinan penggunaan komersial), serta bagaimana memperlakukan kontribusi pihak ketiga.

### B. Satu Data Kementerian Lingkungan Hidup / Badan Pengendalian Lingkungan Hidup

**Sumber primer yang diperiksa**
- Kebijakan data: https://satudata.kemenlh.go.id/tentang/kebijakan
- Katalog dataset: https://satudata.kemenlh.go.id/dataset
- Contoh dataset Indeks Kualitas Lingkungan Hidup: https://satudata.kemenlh.go.id/dataset/indeks-kualitas-lingkungan-hidup-iklh
- Portal: https://satudata.kemenlh.go.id/

**Bukti positif**
- Kebijakan portal membedakan data berstatus Terbuka dan Terbatas.
- Kebijakan menyebut dataset berstatus Terbuka dapat diakses, disebarluaskan, dan dimanfaatkan kembali.
- Bagian hak cipta/penggunaan kembali menyatakan pengguna diperbolehkan menyalin, membagikan, dan mengolah kembali dataset terbuka, dengan atribusi kepada Kementerian Lingkungan Hidup serta unit kerja penghasil data.
- Katalog memiliki kategori sektoral, termasuk tata lingkungan, pencemaran, sampah/limbah, perubahan iklim, penegakan hukum, dan dukungan manajemen.

**Risiko dan batasan**
- Izin hanya berlaku pada dataset yang benar-benar diklasifikasikan Terbuka; dataset Terbatas memerlukan persetujuan walidata/instansi.
- Kebijakan menyebut perlindungan data pribadi dan masking/anonymization, tetapi setiap berkas tetap perlu diperiksa agar tidak memuat identitas pribadi atau informasi terbatas.
- Sebagian besar katalog tampak berupa dataset sektoral/terstruktur. Belum terbukti bahwa tersedia volume besar teks naratif yang cocok untuk korpus bahasa umum.
- Kebijakan portal belum secara eksplisit menyebut LLM training, checkpoint, atau distribusi bobot. Penggunaan ulang dataset terbuka merupakan sinyal positif, bukan pengganti klarifikasi khusus.
- Setiap dataset mungkin memiliki catatan lisensi, produsen, dan sumber yang berbeda.

**Keputusan**
- Status: HOLD / PRIORITAS KLARIFIKASI.
- Lanjutkan hanya pada dataset berlabel Terbuka yang mempunyai unit penghasil, tanggal, metode, sumber, dan lisensi/ketentuan yang jelas.
- Prioritaskan dokumen kajian atau analisis naratif yang diterbitkan langsung oleh kementerian, bukan tabel mentah. Periksa hak pihak ketiga dan data pribadi sebelum intake.

### C. BRIN Publishing dan jurnal BRIN

**Sumber primer yang diperiksa**
- Kebijakan open access buku: https://penerbit.brin.go.id/press/openaccess
- Hak cipta dan lisensi buku: https://penerbit.brin.go.id/press/copylicense
- Contoh kebijakan jurnal BACA: https://ejournal.brin.go.id/baca/CopyrightNotice
- Contoh kebijakan jurnal Masyarakat Indonesia: https://ejournal.brin.go.id/jmi/openAccessPolicy

**Temuan**
- Kebijakan buku BRIN Publishing menyatakan buku terbitannya memakai CC BY-NC-SA 4.0.
- Kebijakan jurnal tidak seragam. Contoh BACA menggunakan CC BY-SA 4.0 secara default, sedangkan Masyarakat Indonesia menggunakan CC BY-NC-SA 4.0.
- Pada beberapa jurnal, penulis tetap memegang hak cipta; lisensi alternatif hanya berlaku jika disetujui tertulis dan ditampilkan pada halaman artikel/PDF.

**Risiko**
- CC BY-NC-SA memuat pembatasan NonCommercial dan kewajiban ShareAlike. Ini tidak boleh diasumsikan kompatibel dengan seluruh rencana distribusi/penggunaan GPIT.
- CC BY-SA tetap membawa kewajiban ShareAlike untuk adaptasi. Dampak lisensi terhadap dataset turunan, model, atau checkpoint memerlukan penilaian hukum tersendiri.
- Label open access berarti akses terbuka, bukan lisensi tanpa batas.
- Lisensi jurnal harus dicek pada setiap artikel, bukan hanya nama penerbit.

**Keputusan**
- Status: HOLD / BUKAN PRIORITAS.
- Jangan menggabungkan buku atau artikel BRIN ke korpus GPIT secara massal.
- Hanya tinjau karya tertentu jika lisensi pada halaman artikel/PDF jelas dan peninjau manusia menyetujui konsekuensi lisensinya.

### D. SIBI / Kemendikdasmen

**Sumber primer yang diperiksa**
- Siaran pers integrasi SIBI dan SLiMS: https://internal-portal.kemdikbud.go.id/siaran-pers/15446-kemendikdasmen-mengintegrasikan-sibi-dan-slims-untuk-perluas-akses-buku-digital
- Siaran pers Pojok SIBI: https://internal-portal.kemdikbud.go.id/siaran-pers/15441-kemendikdasmen-hadirkan-pojok-sibi-untuk-perluas-akses-buku-bermutu
- UU Sistem Perbukuan: https://sma.dikdasmen.go.id/data/files/UU%20NOMOR%203%20Tahun%202017%20Tentang%20Sistem%20Perbukuan.pdf

**Temuan**
- SIBI menyediakan buku teks dan nonteks dari PAUD sampai SMK yang dapat dibaca/diunduh gratis.
- Koleksi dapat mencakup buku dari penerbit swasta maupun masyarakat.
- UU Sistem Perbukuan mengatur pengembangan dan distribusi buku elektronik, termasuk ketentuan pengunduhan/penggandaan buku teks utama; ketentuan tersebut tidak boleh ditafsirkan sebagai izin umum untuk seluruh koleksi SIBI atau pelatihan AI tanpa pemeriksaan karya dan aturan turunannya.

**Keputusan**
- Status: HOLD.
- Akses gratis bukan bukti lisensi CC atau izin pelatihan.
- Setiap buku harus diperiksa halaman hak cipta, penulis/penerbit, edisi, lisensi, dan izin penggunaan ulang. Buku dari penerbit swasta/masyarakat tidak boleh diasumsikan milik pemerintah.

### E. BMKG

**Sumber primer yang diperiksa**
- Ketentuan penggunaan BMKG: https://www.bmkg.go.id/ketentuan-penggunaan
- Ketentuan penggunaan PPSDM MKG: https://ppsdm.bmkg.go.id/term-of-use
- Perpustakaan BMKG: https://perpustakaan.bmkg.go.id/

**Temuan**
- BMKG melarang program, skrip, agen pengumpul data, atau robot untuk pengambilan otomatis/scraping pada antarmuka publik.
- Ketentuan BMKG mengizinkan pemanfaatan konten dengan atribusi “Sumber: BMKG”, kredit, judul, tanggal akses, penulis jika ada, dan tautan langsung.
- Pengemasan ulang, integrasi ke aplikasi pihak ketiga, atau penggunaan komersial memerlukan izin tertulis resmi.
- Produk kartografi, infografik, dan materi edukasi dinyatakan sebagai kekayaan intelektual BMKG.

**Keputusan**
- Status: HOLD / TIDAK BOLEH SCRAPE.
- Tidak melakukan scraping. Jika suatu saat diperlukan, minta jalur API/kerja sama dan izin tertulis yang secara spesifik mencakup pelatihan model, penyimpanan checkpoint, dan distribusi.

## Matriks keputusan

| Sumber | Bukti penggunaan ulang | Kesesuaian teks naratif | Risiko utama | Status |
|---|---|---|---|---|
| BPS | Ketentuan penggunaan luas dengan atribusi | Sedang; publikasi campuran narasi/tabel | Sumber pihak ketiga dan cakupan AI belum dikonfirmasi | HOLD, prioritas |
| Satu Data KemenLH | Dataset Terbuka boleh disalin/dibagikan/diolah dengan atribusi | Belum terukur; cenderung sektoral | Status per dataset, privasi, cakupan AI | HOLD, prioritas |
| BRIN Publishing | CC BY-NC-SA untuk buku; jurnal bervariasi | Tinggi pada buku/artikel | NonCommercial, ShareAlike, lisensi per karya | HOLD |
| SIBI | Akses baca/unduh gratis | Tinggi | Tidak sama dengan lisensi; banyak penerbit | HOLD |
| BMKG | Atribusi; izin tertulis untuk penggunaan tertentu | Ada materi edukasi | Larangan scraping; izin integrasi/komersial | HOLD, jangan scrape |

## Rencana kerja berikutnya

1. **Klarifikasi BPS dan KemenLH melalui kanal resmi**, dengan pertanyaan terfokus: apakah ketentuan penggunaan ulang mereka mencakup korpus pretraining/SFT LLM, penyimpanan checkpoint, distribusi checkpoint, dan penggunaan komersial; bagaimana menangani kontribusi pihak ketiga; serta apakah ada batasan kuota/API/akses otomatis.
2. **Pemeriksaan sampel metadata tanpa pengunduhan massal**: pilih sejumlah kecil publikasi/dataset yang sudah memiliki halaman resmi; catat pemilik, unit penghasil, lisensi, sumber data, bahasa, format, jumlah teks naratif, dan pengecualian.
3. **Ukur potensi korpus secara konservatif** hanya setelah izin dan metode akses jelas. Jangan menyamakan jumlah halaman, ukuran PDF, baris tabel, atau token dengan kata naratif berkualitas.
4. **Peninjauan orang dewasa** atas jawaban lembaga dan implikasi lisensi. GPIT tetap tidak boleh menggunakan sumber HOLD.
5. Setelah ada persetujuan tertulis dan pemeriksaan sampel, baru siapkan manifest intake dengan URL, tanggal akses, hash berkas, versi, atribusi, lisensi, dan status per item.

## Batas kesimpulan

Ini adalah audit sumber publik dan inventarisasi risiko, bukan pendapat hukum atau persetujuan lisensi. Tidak ada sumber dalam dokumen ini yang telah disetujui untuk pelatihan. Tidak ada berkas dataset yang diunduh atau dimasukkan ke GPIT. Semua keputusan akhir tentang hak, lisensi, dan penggunaan model harus ditinjau orang dewasa yang kompeten; bila perlu, mintakan nasihat hukum.

## Referensi primer yang diperiksa

1. BPS, Syarat Penggunaan: https://www.bps.go.id/id/term-of-use
2. BPS, Statistik Indonesia 2025: https://www.bps.go.id/id/publication/2025/02/28/8cfe1a589ad3693396d3db9f/statistik-indonesia-2025.html
3. BPS, Katalog Publikasi BPS 2025: https://www.bps.go.id/id/publication/2026/01/28/f7a8deb4aee950f1d93b3b2f/katalog-publikasi-badan-pusat-statistik-2025.html
4. Satu Data KemenLH, Kebijakan Data: https://satudata.kemenlh.go.id/tentang/kebijakan
5. Satu Data KemenLH, Katalog Dataset: https://satudata.kemenlh.go.id/dataset
6. BRIN Publishing, Open Access Policy: https://penerbit.brin.go.id/press/openaccess
7. BRIN Publishing, Copyright and Licensing: https://penerbit.brin.go.id/press/copylicense
8. Kemendikdasmen, integrasi SIBI dan SLiMS: https://internal-portal.kemdikbud.go.id/siaran-pers/15446-kemendikdasmen-mengintegrasikan-sibi-dan-slims-untuk-perluas-akses-buku-digital
9. BMKG, Ketentuan Penggunaan: https://www.bmkg.go.id/ketentuan-penggunaan
