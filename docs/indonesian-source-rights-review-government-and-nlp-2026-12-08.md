# GPIT — Penelusuran Sumber Bahasa Indonesia: jalur dokumen pemerintah dan dataset NLP (2026-12-08)

## Ringkasan keputusan

Penelusuran ini menemukan satu jalur sumber primer yang layak diteliti lebih lanjut: teks peraturan perundang-undangan dan putusan pengadilan yang diterbitkan secara resmi. Pasal 42 UU No. 28 Tahun 2014 menyatakan bahwa tidak ada Hak Cipta atas peraturan perundang-undangan dan putusan pengadilan/penetapan hakim. Portal JDIH ANRI menyatakan dokumen hukum dapat diakses dan diunduh publik. Ini merupakan dasar yang lebih kuat daripada sekadar label lisensi pada salinan dataset pihak ketiga.

Namun, statusnya **CANDIDATE / HOLD**, bukan persetujuan otomatis untuk pelatihan. Kita tetap perlu mengidentifikasi dokumen primer, memastikan versi dan kelengkapan, memisahkan lampiran atau materi pihak ketiga, mengecek data pribadi/rahasia, serta meminta peninjauan orang dewasa yang memahami aspek hukum. Koleksi ini juga dominan bahasa hukum formal, sehingga tidak boleh menjadi satu-satunya korpus GPIT.

Tidak ada data yang diunduh atau dimasukkan ke pipeline pelatihan dalam tahap ini.

## 1. Jalur prioritas: dokumen hukum resmi

### Dasar dan bukti yang ditemukan
- UU No. 28 Tahun 2014 tentang Hak Cipta, Pasal 42, mencantumkan peraturan perundang-undangan dan putusan pengadilan/penetapan hakim sebagai jenis karya yang tidak memiliki Hak Cipta: https://www.wipo.int/wipolex/en/legislation/details/15600
- JDIH ANRI menyatakan portal dapat diakses gratis, tanpa registrasi, dan dokumen dengan lampiran digital dapat diunduh sebagai PDF: https://jdih.anri.go.id/
- Contoh aturan pengelolaan dokumen hukum JDIH Komisi menyebut dokumen hukum dapat disebarluaskan untuk kebutuhan publik kecuali termasuk informasi yang dikecualikan: https://peraturan.go.id/files/bn850-2020.pdf

### Penilaian GPIT
- Kecocokan bahasa: tinggi untuk bahasa Indonesia formal, definisi, struktur pasal, istilah administrasi, dan penalaran berbasis aturan.
- Kecocokan untuk model umum: terbatas. Materi hukum tidak mewakili percakapan sehari-hari, sains umum, matematika, atau bahasa informal.
- Status: **HOLD / perlu kurasi primer dan tinjauan manusia**.
- Batas aman: hanya ambil teks peraturan/putusan yang memang diterbitkan sebagai dokumen resmi; jangan otomatis mengambil komentar, anotasi, ringkasan editorial, jurnal, buku, atau lampiran pihak ketiga.
- Perlindungan data: putusan atau berkas yang memuat data pribadi, identitas anak, informasi sensitif, atau bagian yang dikecualikan harus dikecualikan atau ditangani melalui proses peninjauan yang sesuai.
- Atribusi/provenance: simpan lembaga penerbit, nomor dan tahun dokumen, URL resmi, tanggal akses, versi/nomor perubahan, hash berkas, dan rentang halaman/teks asal.
- Catatan hukum: Pasal 42 adalah dasar terkait Hak Cipta atas jenis karya tertentu; itu bukan pengganti pemeriksaan aturan akses, kerahasiaan, data pribadi, integritas dokumen, maupun syarat penggunaan portal.

### Tahapan sebelum dapat dipertimbangkan
1. Pilih satu koleksi JDIH resmi dan batasi hanya jenis dokumen yang jelas.
2. Buat inventaris metadata tanpa mengunduh massal: judul, jenis, nomor, tahun, penerbit, URL, status berlaku, dan format.
3. Periksa sampel dokumen primer dan lampiran untuk memastikan isinya benar-benar teks resmi.
4. Minta peninjauan orang dewasa terhadap dasar hukum, pengecualian, privasi, dan rencana penggunaan model.
5. Baru setelah ada keputusan tertulis dalam manifest, jalankan intake read-only. Jangan mengubah status HOLD hanya berdasarkan ketersediaan unduhan.

## 2. Portal data pemerintah: terbuka untuk reuse, tetapi bukan otomatis korpus teks

### Satu Data Kementerian Perdagangan
Syarat portal menyatakan data publik dapat diakses/diunduh gratis, digunakan untuk analisis/akademik/bisnis, diolah atau digabungkan dengan data lain, dengan atribusi sumber: https://satudata.kemendag.go.id/syarat-ketentuan

Penilaian: kebijakan reuse dan atribusi relatif jelas pada tingkat portal. Namun sebagian besar data yang ditawarkan adalah statistik/perdagangan tabular, bukan teks naratif. Potensi manfaatnya lebih cocok untuk dataset fakta terstruktur, evaluasi, atau contoh tanya-jawab berbasis tabel setelah setiap dataset dan sumbernya ditinjau. Status: **HOLD per dataset** sampai syarat dataset, sumber, privasi, dan relevansi teks diperiksa.

### Satu Data Kementerian Lingkungan Hidup
Kebijakan portal menyatakan dataset terbuka boleh disalin, dibagikan, dan diolah kembali dengan atribusi Kementerian dan unit penghasil data; dataset terbatas memerlukan persetujuan: https://satudata.kemenlh.go.id/tentang/kebijakan

Penilaian: ketentuan portal membantu, tetapi tiap dataset tetap harus diperiksa. Data lingkungan bisa berupa angka, tabel, atau geospasial dan bukan otomatis bahan pretraining bahasa. Status: **HOLD per dataset**.

### Portal data.go.id
Portal resmi Satu Data Indonesia mengagregasi dataset pemerintah pusat dan daerah, tetapi halaman portal juga menyebut sedang dilakukan kurasi dataset: https://data.go.id/ dan https://data.go.id/about

Penilaian: gunakan sebagai katalog untuk menemukan pemilik data, bukan sebagai lisensi blanket untuk semua dataset yang terdaftar. Status: **HOLD per dataset**.

## 3. Dataset NLP tambahan yang diperiksa

### IGED — Indonesian Grammar Error Correction
Sumber: https://huggingface.co/datasets/syauqie/IGED
Dataset card menyatakan CC BY 4.0 dan 1.345.096 pasangan kalimat. Card menjelaskan sumber kalimat dasar berasal dari 150.466 artikel berita dari enam situs dan 800 skripsi S1; sebagian kesalahan dibuat sintetis dengan aturan dan LLM. Kartu juga mewajibkan atribusi dan sitasi paper CASTLE.

Masalah yang belum terselesaikan:
- CC BY pada rilis IGED tidak dengan sendirinya membuktikan bahwa semua teks berita dan skripsi sumber boleh dilisensikan ulang oleh pembuat dataset.
- Enam situs berita merupakan sumber pihak ketiga; akses bebas bukan bukti izin untuk menyalin atau melisensikan ulang artikel.
- Status hak atas 800 skripsi dan izin dari penulis/institusi belum dibuktikan secara terperinci dalam card.
- Data sintetis tetap mewarisi persoalan hak atas teks sumber bila dibuat dari teks yang tidak berizin.

Kegunaan: berpotensi berguna untuk tugas koreksi tata bahasa/SFT yang sempit, bukan korpus pretraining umum. Status: **HOLD** sampai ada bukti izin dan provenance per sumber.

Sumber primer terkait korpus berita yang disebut: Mendeley Data menjelaskan 150.466 artikel berasal dari Kompas, Tempo, Merdeka, Republika, Viva, dan Tribunnews serta menyebut tujuan riset: https://data.mendeley.com/datasets/2zpbjs22k3/1

### IndoNLI
Sumber paper: https://aclanthology.org/2021.emnlp-main.821/
Sumber kode dan penjelasan lisensi: https://github.com/ir-nlp-csui/indonli
Repositori menjelaskan premis berasal dari Wikipedia Indonesia, berita, dan web; lisensi campuran meliputi CC BY-SA 3.0, CC BY-SA 4.0, dan Apache 2.0. IndoNLI juga mencakup data human-elicited dan data terjemahan MNLI.

Penilaian:
- Label multi-lisensi tidak boleh diratakan menjadi satu lisensi yang berlaku untuk seluruh baris.
- Baris Wikipedia/UD berpotensi membawa kewajiban share-alike dan atribusi.
- Komponen IndoSum Apache 2.0 harus dipisahkan dengan provenance yang bisa dibuktikan.
- Data NLI adalah pasangan premis-hipotesis khusus tugas, bukan teks umum yang cukup untuk pretraining.
Status: **HOLD per komponen**. Jangan gunakan satu dump gabungan sebelum setiap komponen dan baris dapat dipetakan ke sumber serta lisensinya.

### Indonesian Frog Storytelling Corpus
Sumber: https://github.com/davidmoeljadi/corpus-frog-storytelling
Dataset Hugging Face: https://huggingface.co/datasets/bigscience-data/roots_id_indonesian_frog_storytelling_corpus
Dataset card mencantumkan CC BY-SA 4.0, survei storytelling berdasarkan 28 gambar, dan ukuran kurang dari 1.000 contoh pada indeks Hugging Face.

Penilaian:
- Ukurannya sangat kecil untuk pretraining.
- Perlu memeriksa lisensi pada repositori sumber, izin penggunaan narasi partisipan, persetujuan partisipan, serta hak atas materi pemicu gambar.
- Lisensi pada mirror atau subset agregasi bukan bukti tunggal atas seluruh hak yang diperlukan.
Status: **HOLD**; kemungkinan manfaat hanya untuk penelitian bahasa/variasi narasi setelah izin dan provenance diperjelas.

## 4. Ringkasan status

| Sumber/jalur | Potensi | Masalah utama | Status |
|---|---|---|---|
| Dokumen hukum resmi JDIH | Bahasa formal dan pengetahuan hukum | Kurasi dokumen, privasi, lampiran, versi, tinjauan hukum | HOLD / kandidat prioritas |
| Satu Data Kemendag | Data fakta terstruktur | Bukan korpus teks; pemeriksaan per dataset | HOLD per dataset |
| Satu Data KemenLH | Data lingkungan terstruktur | Pemeriksaan per dataset dan privasi | HOLD per dataset |
| data.go.id | Katalog sumber pemerintah | Lisensi dan pemilik berbeda-beda | HOLD per dataset |
| IGED | Koreksi tata bahasa, pasangan kalimat | Hak berita/skripsi sumber belum dibuktikan | HOLD |
| IndoNLI | Penalaran NLI | Lisensi campuran dan provenance komponen | HOLD per komponen |
| Frog Storytelling | Narasi lisan/tulisan | Sampel kecil, persetujuan partisipan, hak sumber | HOLD |

## 5. Keputusan teknis untuk GPIT

1. Jangan mengunduh atau melatih dari kandidat di atas pada tahap ini.
2. Tambahkan jalur dokumen hukum resmi sebagai kandidat baru yang diteliti lebih dahulu, tetapi jangan gabungkan ke korpus umum tanpa penyeimbangan domain.
3. Untuk portal data pemerintah, evaluasi dataset satu per satu dan prioritaskan dataset yang benar-benar memiliki teks naratif serta kebijakan reuse yang eksplisit.
4. Untuk IGED dan IndoNLI, jangan gunakan rilis gabungan sebelum provenance sumber dan hak tiap komponen dapat diverifikasi.
5. Pertahankan seluruh sumber pada status HOLD sampai bukti, keputusan peninjau manusia, dan metadata provenance dicatat dalam manifest.
6. Setelah sumber lolos tinjauan, lakukan intake read-only dengan alat kurasi GPIT. Hitung kata dan token secara terpisah; jangan menyamakan jumlah baris dengan jumlah kata atau kualitas pengetahuan.

## Kesimpulan

Jalur paling menjanjikan dari penelusuran ini bukan mengambil dataset NLP besar secara membabi buta, melainkan membangun korpus dokumen primer resmi yang provenance-nya bisa dilacak, lalu melengkapinya dengan sumber bahasa umum yang haknya jelas. Dokumen hukum dapat memberi kedalaman pada satu domain, tetapi GPIT tetap membutuhkan sumber legal lain yang mewakili bahasa sehari-hari, sains, pendidikan, dan dialog. Belum ada sumber dalam laporan ini yang mendapat persetujuan pelatihan.


## 6. Audit lebih dalam: JDIH ANRI sebagai kandidat korpus

Pemeriksaan langsung terhadap katalog JDIH ANRI menunjukkan bahwa portal ini berguna sebagai sumber primer untuk **produk hukum ANRI**, tetapi tidak tepat diperlakukan sebagai korpus hukum nasional yang luas.

### Temuan katalog dan cakupan
- Halaman daftar peraturan menampilkan sekitar 737 entri dan filter berdasarkan kata kunci, bentuk hukum, tahun, bidang hukum, serta status: https://jdih.anri.go.id/peraturan
- Halaman statistik menampilkan angka berbeda, yaitu 734 peraturan, sementara halaman utama/daftar menampilkan 736–737. Angka-angka ini tidak konsisten antarhalaman dan harus dianggap sebagai hitungan portal yang berubah atau belum tersinkron, bukan ukuran korpus tervalidasi: https://jdih.anri.go.id/statistik
- Profil JDIH ANRI menyatakan dokumen yang dikelola berkaitan dengan bidang kearsipan. Jadi cakupan substansinya bersifat institusi/arsip, bukan representasi seluruh bidang hukum Indonesia: https://jdih.anri.go.id/page/jdihanri
- Portal juga memisahkan koleksi peraturan, monografi, artikel, putusan, dan dokumen langka. Kategori-kategori tersebut tidak boleh digabung sebagai satu korpus peraturan karena status hak dan jenis dokumennya berbeda.

### Sampel metadata dokumen
Sampel halaman Peraturan ANRI Nomor 6 Tahun 2026 menunjukkan metadata nomor, tahun, bentuk hukum, tanggal penetapan/pengundangan, penandatangan, pemrakarsa, sumber Berita Negara, serta dua berkas PDF (naskah dan abstrak). Namun, beberapa kolom seperti T.E.U/pengarang, bidang hukum, urusan pemerintahan, lokasi, dan bahasa tidak diisi: https://jdih.anri.go.id/peraturan/peraturan-arsip-nasional-republik-indonesia-nomor-6-tahun-2026-tentang-perubahan-atas-peraturan-kepala-arsip-nasional-republik-indonesia-nomor-33-tahun-2016-tentang-penetapan-dan-penggunaan-logo-arsip-nasional-republik-indonesia-6-2026

Sampel lain, Peraturan ANRI Nomor 5 Tahun 2026, memiliki informasi relasi pencabutan/peraturan terkait dan dua PDF terpisah. Ini menunjukkan metadata relasi hukum berpotensi membantu deduplikasi dan pelacakan versi, tetapi perlu diambil serta divalidasi per dokumen: https://jdih.anri.go.id/peraturan/peraturan-arsip-nasional-republik-indonesia-nomor-5-tahun-2026-tentang-organisasi-dan-tata-kerja-balai-besar-arsip-statis-dan-arsip-penanggulangan-bencana-5-2026

### Kualitas dan batas penggunaan
- **Kelebihan:** sumber lembaga pemerintah; halaman dokumen menyediakan identitas dan relasi hukum; PDF naskah resmi tersedia untuk sejumlah entri.
- **Keterbatasan:** koleksi berfokus pada urusan kearsipan/ANRI; beberapa metadata kosong; jumlah katalog tidak konsisten antarhalaman; dokumen abstrak harus dipisahkan dari naskah peraturan; beberapa entri berupa keputusan atau surat edaran sehingga klasifikasi hukumnya harus dicek.
- Akses gratis dan tombol unduh hanya membuktikan aksesibilitas, bukan pernyataan eksplisit bahwa seluruh konten portal boleh diambil massal untuk pelatihan dan distribusi checkpoint.
- Jangan mengikutsertakan monografi, artikel/jurnal, dokumen langka, berita, rancangan peraturan, atau lampiran yang memuat karya pihak ketiga hanya karena berada pada portal yang sama.
- Untuk putusan, jangan memakai data perkara sebagai korpus sebelum kebijakan anonimisasi dan pemeriksaan identitas/data pribadi dipenuhi. Pedoman pengadilan mengharuskan pengaburan kategori informasi tertentu, termasuk NIK dan identitas anak serta pihak pada perkara tertentu: https://jdih.mahkamahagung.go.id/download-file-satker/keputusan-ketua-pengadilan-negeri-kandangan-kelas-ib-nomor-39kpnw15-u2ski2026

### Keputusan untuk GPIT
JDIH ANRI diturunkan dari kandidat umum menjadi **kandidat domain sempit / HOLD**. Jika kelak ditinjau dan disetujui orang dewasa, gunakan hanya naskah peraturan primer yang jelas, bukan seluruh koleksi. Jangan menyimpulkan volume kata sebelum PDF resmi diperiksa dan dihitung. Tidak ada unduhan atau pelatihan yang dilakukan pada audit ini.

### Rencana inventaris aman berikutnya
1. Buat daftar metadata dari halaman katalog yang dapat dibaca publik tanpa mengunduh PDF secara massal.
2. Simpan judul, nomor, tahun, jenis, status, penerbit, URL halaman, URL PDF naskah, URL PDF abstrak, relasi perubahan/pencabutan, dan tanggal pemeriksaan.
3. Tandai dokumen yang metadata intinya kosong, statusnya tidak jelas, atau merupakan keputusan internal sebagai perlu review.
4. Periksa sampel kecil naskah primer secara manual untuk kualitas teks, lampiran, duplikasi, dan materi non-peraturan.
5. Minta orang dewasa menilai dasar penggunaan dan batas pemrosesan sebelum intake apa pun.
