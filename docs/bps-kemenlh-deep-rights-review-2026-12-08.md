# Pemeriksaan Mendalam Kandidat BPS dan Satu Data KemenLH untuk GPIT
Tanggal pemeriksaan: 2026-12-08

## Ringkasan keputusan

Belum ada sumber yang dinaikkan menjadi APPROVED. Dua kandidat tetap HOLD, dengan alasan yang berbeda:

- **BPS: HOLD — perlu klarifikasi tertulis untuk penggunaan publikasi sebagai data pelatihan.** Ketentuan umum situs BPS memberi izin penggunaan, penyalinan, distribusi, transmisi, serta pengembangan/pengubahan/pengekstraksian konten kepada pihak ketiga, dengan atribusi. Namun, publikasi tertentu memuat larangan reproduksi komersial tanpa izin tertulis dan menyatakan sumber datanya berasal dari BPS serta institusi lain. Ketentuan WebAPI BPS juga melarang automated scraping/harvesting yang membebani layanan dan mensyaratkan persetujuan/perjanjian untuk penggunaan komersial. Ada perbedaan cakupan antara website, publikasi tertentu, dan WebAPI yang harus dijelaskan oleh BPS.
- **Satu Data KemenLH: HOLD — kebijakan penggunaan ulang dataset terbuka cukup jelas untuk salin/bagikan/olah dengan atribusi, tetapi belum secara eksplisit menyebut pretraining/SFT, penyimpanan checkpoint, distribusi bobot model, atau hak atas komponen pihak ketiga.** Dataset yang ditemukan cenderung indikator/tabular, bukan korpus teks naratif besar. Katalog publikasi yang diperiksa saat ini menampilkan 0 dokumen.

Tidak ada data diunduh, tidak ada scraping, tidak ada dataset dimasukkan ke intake, dan tidak ada pelatihan dijalankan.

## 1. BPS

### 1.1 Ketentuan umum situs

Halaman resmi BPS Syarat Penggunaan:
https://www.bps.go.id/id/term-of-use

Butir 12 menyatakan materi situs, termasuk data/kumpulan data statistik, publikasi, laporan resmi, bagan/grafik, informasi, dokumentasi, dan embedded content tunduk pada hak cipta, merek dagang, dan hak kepemilikan lain; pemerintah/BPS/lembaga hukum bertanggung jawab memiliki, melisensikan, atau mengendalikan hak terkait.

Butir 13 memberikan penggunaan gratis, global, berkelanjutan, non-eksklusif untuk penggunaan data (komersial maupun nonkomersial), penyalinan, distribusi/transmisi, dan pemanfaatan konten/layanan untuk pengembangan, pengubahan, atau pengekstraksian kepada pihak ketiga dengan cara apa pun. Syaratnya termasuk penggunaan yang sah, kredit kepada BPS (judul, tanggal akses, penulis bila ada, tautan langsung), dan larangan menyiratkan dukungan BPS.

**Penilaian:** ini merupakan dasar penggunaan ulang yang luas untuk konten situs, tetapi bukan bukti bahwa setiap unsur di setiap publikasi dimiliki atau dilisensikan BPS. Butir 12 sendiri mengakui adanya hak kepemilikan lain. Materi pihak ketiga, ilustrasi, foto, tabel yang disediakan lembaga lain, dan lampiran harus ditandai serta dikecualikan atau dibuktikan izinnya secara terpisah.

### 1.2 Contoh publikasi: Statistik Indonesia 2025

Halaman resmi:
https://www.bps.go.id/id/publication/2025/02/28/8cfe1a589ad3693396d3db9f/statistik-indonesia-2025.html

Metadata yang terlihat:
- Katalog 1101001; publikasi 03200.25004.
- Terbit 28 Februari 2025.
- Bahasa Indonesia dan Inggris.
- File 16.14 MB; 852 halaman.
- Abstrak menyebut data bersumber dari BPS dan institusi lain.

Teks buku yang terindeks menyebut sumber ilustrasi cover dari Freepik dan memuat pernyataan: reproduksi/penggandaan sebagian atau seluruh isi buku untuk tujuan komersial dilarang tanpa izin tertulis BPS.

Rujukan:
- Halaman publikasi: https://www.bps.go.id/id/publication/2025/02/28/8cfe1a589ad3693396d3db9f/statistik-indonesia-2025.html
- PDF/teks terindeks, metadata penerbit dan pernyataan hak: https://web-api.bps.go.id/download.php?f=wL73dHqilga3NnXbwNMqkFFQY0Vpa2ZYWVd4akM3T0RuajJnK2JNTnE2dFBwYzlwK0NiTXlUN2hvbU9sR09VZjVmV29OeTJ3b1kyMmM1S3FtNnJ3aXptVlZWMVp0TzBLdkJSTlRrQmRpT2tnWlVpcGhLSFppeC82c0V3eWVBQ3JoZ0tXdDVJK1lyallVaW1BOVVYaWk3WTVWWmNTYUUxNmliM3VRclAwUHA4Nnl2ZWlrUVhPdXNGbUNabGY2M28wbkhlQnJUNHR3MGUrTzU5bFJQRTZpRXFTMDJEbTVIMXNwWVN6dFlybU82QTJoZmR2V0JsYUM3eE9Ub3JFWDF1eHFLY1JzN0pqWURkZzQzMGs%3D

**Penilaian:** publikasi ini tidak boleh dimasukkan secara menyeluruh ke GPIT hanya berdasarkan ketentuan umum situs. Pernyataan khusus di buku dan sumber multi-institusi memerlukan rekonsiliasi tertulis. Jika model GPIT akan digunakan secara komersial atau checkpoint-nya didistribusikan, persoalan izin komersial menjadi semakin penting.

### 1.3 WebAPI BPS

Ketentuan resmi:
https://webapi.bps.go.id/developer/

Temuan:
- Pengguna harus mendaftar dan mendaftarkan aplikasi sesuai tujuan penggunaan; akses memakai kredensial.
- Data/konten WebAPI tunduk pada ketentuan BPS yang berlaku.
- Atribusi API wajib ditampilkan untuk aplikasi yang menggunakan data API.
- Ketentuan melarang scraping, harvesting, polling, atau pengambilan otomatis yang membebani layanan, serta melarang pengakalan rate limit.
- Penggunaan WebAPI untuk tujuan komersial hanya diperbolehkan dengan persetujuan, perjanjian kerja sama, atau ketentuan khusus dari BPS.
- Data hasil olahan harus mempertahankan konteks, definisi, sumber, periode referensi, dan metadata.

**Penilaian:** jangan gunakan WebAPI sebagai jalur bulk ingestion untuk GPIT. Jangan membuat crawler/harvester. Jika BPS menyetujui penggunaan untuk model, minta jalur resmi, kuota, dan ketentuan tertulis.

### 1.4 Kandidat konten BPS yang perlu diprioritaskan

- Publikasi bertema statistik sosial, kesejahteraan, demografi, ekonomi, dan lingkungan dapat menambah pengetahuan faktual, tetapi banyak berisi tabel/indikator, bukan teks percakapan atau penjelasan panjang.
- Statistik Indonesia 2025 bukan kandidat bersih karena data multi-sumber dan pernyataan hak pada buku.
- Statistik Lingkungan Hidup Indonesia 2026 dapat diperiksa sebagai kandidat domain, tetapi jangan menganggap aman hanya karena diterbitkan BPS. Periksa halaman hak cipta, sumber tiap bab/tabel, dan lampiran sebelum intake.
- Data statistik terstruktur dapat berguna sebagai knowledge/reference layer atau sumber untuk pembuatan contoh yang ditulis ulang secara independen, tetapi penggunaan demikian tetap memerlukan dasar izin yang jelas dan provenance.

## 2. Satu Data Kementerian Lingkungan Hidup

### 2.1 Kebijakan penggunaan ulang

Kebijakan resmi:
https://satudata.kemenlh.go.id/tentang/kebijakan

Butir 1-3 menyatakan dataset berstatus Terbuka dapat diakses, disebarluaskan, dan dimanfaatkan; dataset Terbuka dapat disalin, dibagikan, dan diolah kembali dengan atribusi Kementerian Lingkungan Hidup serta unit kerja penghasil data. Dataset Terbatas memerlukan persetujuan walidata/instansi. Kebijakan juga menyatakan perlindungan data pribadi dan masking/anonymization.

FAQ:
https://satudata.kemenlh.go.id/tentang/faq

FAQ menyatakan dataset terbuka dapat digunakan untuk penelitian, pendidikan, dan pengembangan aplikasi dengan atribusi. FAQ tidak secara eksplisit menyebut pelatihan model AI atau distribusi checkpoint.

### 2.2 Struktur katalog dan kualitas korpus

Katalog:
https://satudata.kemenlh.go.id/dataset

Topik mencakup tata lingkungan/sumber daya alam, pencemaran, sampah/limbah B3, perubahan iklim, penegakan hukum, dan dukungan manajemen. Contoh entri yang terindeks:
- Indeks Perilaku Ramah Lingkungan Hidup: https://satudata.kemenlh.go.id/dataset/indeks-perilaku-ramah-lingkungan-hidup
- Tingkat Emisi CO2/Emisi Gas Rumah Kaca: https://satudata.kemenlh.go.id/dataset/tingkat-emisi-co-emisi-gas-rumah-kaca-grk
- Jumlah tindak pidana dan sengketa lingkungan hidup ditangani: https://satudata.kemenlh.go.id/dataset/jumlah-tindak-pidana-dan-sengketa-lingkungan-hidup-ditangani
- Layanan KLHS dan Instrumen Lingkungan Hidup: https://satudata.kemenlh.go.id/dataset/layanan-klhs-dan-instrumen-lingkungan-hidup-yang-terintegrasi-dalam-kebijakan-rencana-dan-program

Panduan menyebut format XLSX, CSV, JSON, TXT, preview struktur kolom, dan API per dataset:
https://satudata.kemenlh.go.id/tentang/panduan

**Penilaian:** dataset yang ditemukan terutama berupa indikator dan tabel sektoral. Itu berpotensi berguna sebagai fakta terstruktur, tetapi tidak otomatis menjadi korpus bahasa naratif yang cukup untuk pretraining model umum. Setiap dataset tetap harus diperiksa pada halaman detail dan berkasnya untuk klasifikasi akses, unit produsen, definisi, periode, provenance, lisensi komponen, dan potensi data pribadi.

### 2.3 Katalog publikasi

https://satudata.kemenlh.go.id/publikasi

Pada saat diperiksa, halaman katalog menunjukkan 0 dari 0 dokumen meskipun halaman menyebut kategori peraturan, metadata, petunjuk teknis, panduan, buku, statistik, dan laporan. Ada satu halaman publikasi terindeks, “Spesifikasi Teknis Pemantauan Kualitas Air Tahun 2025”:
https://satudata.kemenlh.go.id/publikasi/spesifikasi-teknis-pemantauan-kualitas-air-tahun-2025

Namun, isi dokumen dan lampiran serta hak komponen belum dapat diverifikasi dari halaman yang tersedia. Tidak boleh dianggap sebagai sumber yang sudah lolos.

### 2.4 Peraturan tata kelola terbaru

Permen LH/BPLH No. 1 Tahun 2026 tentang Satu Data Bidang Lingkungan Hidup:
https://peraturan.bpk.go.id/Details/345150/permen-lhbplh-no-1-tahun-2026

Peraturan ini menggantikan tata kelola sebelumnya dan mengatur standar data, metadata, produsen data, walidata, pengumpulan, pemeriksaan, dan penyebarluasan. Ini mendukung pentingnya memeriksa metadata dan produsen data, tetapi bukan lisensi otomatis untuk seluruh isi dataset.

## 3. Permintaan klarifikasi yang perlu diajukan oleh orang dewasa

### BPS
Minta jawaban tertulis dari BPS tentang:
1. Apakah izin pada butir 13 Syarat Penggunaan situs mencakup pengambilan teks untuk pretraining dan supervised fine-tuning model bahasa yang dikembangkan sendiri?
2. Apakah izin tersebut mencakup penyimpanan salinan kerja/tokenisasi, checkpoint model, distribusi checkpoint, dan penggunaan model oleh publik?
3. Bagaimana butir 13 berinteraksi dengan pernyataan hak cipta khusus dalam publikasi seperti Statistik Indonesia 2025 yang melarang reproduksi komersial tanpa izin tertulis?
4. Apakah izin berbeda untuk data yang dikumpulkan dari situs publikasi dibandingkan WebAPI? Apakah BPS menyediakan kanal resmi untuk pengambilan dataset skala besar tanpa scraping/harvesting?
5. Apakah materi dari instansi lain, ilustrasi, foto, peta, grafik, atau sumber eksternal harus dikecualikan kecuali ada lisensi tersendiri?
6. Apa bentuk atribusi dan retensi provenance minimum yang diminta BPS untuk dataset pelatihan dan model hasil pelatihan?

### KemenLH
Minta jawaban tertulis dari walidata/pengelola Satu Data tentang:
1. Apakah izin “menyalin, membagikan, dan mengolah kembali” dataset Terbuka mencakup pretraining/SFT model bahasa?
2. Apakah izin tersebut mencakup tokenisasi, transformasi, penyimpanan checkpoint, distribusi checkpoint, dan distribusi/layanan model?
3. Apakah semua data pada portal diproduksi sendiri oleh KemenLH atau ada komponen dari pemda, vendor, peneliti, atau pihak ketiga?
4. Bagaimana pengguna membedakan status Terbuka/Terbatas pada setiap file dan API? Apakah status tersebut disertakan dalam metadata yang dapat diarsipkan?
5. Apakah ada dataset naratif/teks panjang yang secara eksplisit disetujui untuk pemanfaatan ulang, bukan hanya tabel indikator?
6. Apa bentuk atribusi, retensi metadata, dan pengecualian data pribadi yang diwajibkan?

Permintaan tersebut belum dikirim. Karena pengguna masih di bawah umur, komunikasi legal dan keputusan penerimaan lisensi harus ditinjau dan dikirim oleh orang dewasa yang bertanggung jawab.

## 4. Keputusan operasional GPIT

- BPS: HOLD. Jangan ingest publikasi utuh sebelum klarifikasi atas konflik antara ketentuan situs dan hak khusus publikasi, serta asal komponen pihak ketiga.
- KemenLH: HOLD. Dataset Terbuka adalah kandidat untuk uji inventaris metadata setelah persetujuan dan pemeriksaan per dataset, tetapi jangan menganggapnya korpus pretraining besar.
- Jangan gunakan WebAPI BPS untuk harvesting otomatis atau bulk ingestion tanpa persetujuan dan jalur resmi.
- Jangan unduh dataset, scrape portal, atau mulai training berdasarkan audit ini.
- Bila izin tertulis diperoleh, lakukan intake read-only, hash, inventaris sumber, pemeriksaan privasi, dan review manusia sebelum mengubah status dataset.
- Preflight GPIT tetap harus menolak semua sumber HOLD. Tidak ada perubahan status legal yang dilakukan oleh dokumen ini.

## 5. Rujukan utama

1. BPS Terms of Use: https://www.bps.go.id/id/term-of-use
2. BPS WebAPI Terms: https://webapi.bps.go.id/developer/
3. BPS Statistik Indonesia 2025: https://www.bps.go.id/id/publication/2025/02/28/8cfe1a589ad3693396d3db9f/statistik-indonesia-2025.html
4. BPS PPID services / attribution information: https://ppid.bps.go.id/app/konten/0000/Layanan-BPS.html
5. KemenLH data policy: https://satudata.kemenlh.go.id/tentang/kebijakan
6. KemenLH FAQ: https://satudata.kemenlh.go.id/tentang/faq
7. KemenLH dataset catalogue: https://satudata.kemenlh.go.id/dataset
8. KemenLH publications catalogue: https://satudata.kemenlh.go.id/publikasi
9. KemenLH data guide: https://satudata.kemenlh.go.id/tentang/panduan
10. Permen LH/BPLH No. 1 Tahun 2026: https://peraturan.bpk.go.id/Details/345150/permen-lhbplh-no-1-tahun-2026

---
**Status akhir audit:** documentation-only; no data download, no external communication, no legal approval, no training authorization.
