# Filmku

**Lupa film? Simpan di Filmku.**

Filmku adalah aplikasi web untuk mencatat film yang pernah ditonton, sedang ditonton, dan ingin ditonton. Seluruh riwayat tontonan tersimpan di satu tempat, lengkap dengan tanggal, tempat menonton, rating pribadi, dan catatan, sehingga mudah dicari kembali.

## Masalah yang Diselesaikan

Film ditonton di banyak tempat (Netflix, Disney+, bioskop), sehingga riwayatnya tersebar dan mudah terlupa. Akibatnya orang bisa menonton ulang film yang sama tanpa sadar, lupa judul film yang disukai, atau kesulitan merekomendasikan film. Catatan manual di notepad biasanya tidak terstruktur dan tidak menyimpan rating atau kesan pribadi. Filmku menjadi satu tempat terpusat untuk mengatasi hal itu.

## Fitur

- **Akun**: daftar, masuk, keluar, dan ganti kata sandi.
- **Beranda**: film trending minggu ini dan film yang akan rilis (data TMDB).
- **Cari Film**: pencarian film dari TMDB tanpa perlu judul lengkap.
- **Detail Film**: sinopsis, sutradara, durasi, genre, pemeran, tanggal rilis, skor, dan trailer.
- **Tambah Film** dengan tiga status:
  - *Sudah Ditonton*: tanggal, tempat menonton, rating pribadi, favorit, catatan.
  - *Sedang Ditonton*: tanggal mulai, durasi terakhir, tempat menonton, target selesai, catatan.
  - *Ingin Ditonton*: rencana tempat menonton, tanggal rencana, prioritas, alasan.
- **Riwayat**: pencarian (judul, genre, tahun, rating), pengurutan, filter status, filter favorit.
- **Statistik dan Ekspor**: total film ditonton, rata-rata rating, genre terbanyak, grafik batang film per bulan, grafik pie genre per bulan, dan unduh riwayat ke Excel.
- **Rekomendasi AI**: pengguna menulis film seperti apa yang diinginkan, lalu Gemini memberi rekomendasi berdasarkan permintaan dan film yang sudah ditonton.

## Teknologi

| Komponen | Teknologi |
|---|---|
| Bahasa | Python 3.12 atau lebih baru |
| Antarmuka web | Streamlit |
| Database | Supabase |
| Data film | TMDB API |
| AI | Google Gemini (`google-genai`) |
| Olah data | Pandas |
| Grafik | Matplotlib |
| Ekspor Excel | OpenPyXL |
| Pengelola paket | uv |
| Kolaborasi | GitHub |

## Struktur Data dan Algoritma

| Kebutuhan | Yang dipakai | Penerapan |
|---|---|---|
| Menyimpan data film | List of dictionary | Riwayat, Beranda, hasil API |
| Mengurutkan riwayat | Sorting (bubble sort) | Urutkan berdasarkan judul, rating, tahun, atau tanggal ditonton |
| Mencari di riwayat | Linear search (pencocokan substring) | Kolom cari di halaman Riwayat |
| Menghitung statistik | Dictionary sebagai penghitung | Jumlah film per bulan dan per genre |

## Struktur Proyek

```
Filmku/
├── app.py              # pintu masuk aplikasi dan navigasi
├── fungsi.py           # fungsi bersama: TMDB, kartu film, pagination, sorting, pencarian
├── readwrite.py        # akses database Supabase
├── pages/
│   ├── login.py
│   ├── register.py
│   ├── beranda.py
│   ├── cari.py
│   ├── detail.py
│   ├── tambah.py
│   ├── riwayat.py
│   ├── statistik.py
│   ├── rekomendasi.py
│   └── profile.py  
├── pyproject.toml
├── uv.lock
└── requirements.txt
```

## Database

Aplikasi memakai dua tabel di Supabase.

- **`users`**: `id`, `username`, `password`
- **`film`**: `username`, `tmdb_id`, `status`, `tempat`, `tgl_tonton`, `catatan`, `rating_pribadi`, `favorit`, `durasi_terakhir`, `target_selesai`, `prioritas`

Tabel `film` hanya menyimpan ID TMDB dan catatan pribadi. Judul, poster, dan genre diambil dari TMDB saat dibutuhkan.

## Alur Pemakaian

1. Daftar akun baru, lalu masuk.
2. Lihat film trending dan film yang akan rilis di Beranda.
3. Cari film, buka detailnya, lalu tambahkan ke Filmku dengan status yang sesuai.
4. Kelola koleksi di Riwayat: cari, urutkan, dan filter.
5. Lihat kebiasaan menonton di Statistik, dan unduh riwayat dalam bentuk Excel.
6. Minta rekomendasi film di halaman Rekomendasi.


## Lisensi

Dirilis dengan lisensi MIT. Lihat berkas [LICENSE](LICENSE).

Data film dan gambar disediakan oleh [TMDB](https://www.themoviedb.org/). Produk ini menggunakan API TMDB tetapi tidak didukung atau disertifikasi oleh TMDB.