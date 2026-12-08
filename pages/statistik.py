import io
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from readwrite import ambildb, ambil_riwayat
from fungsi import ambil_data_film

BULAN_PENDEK = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
BULAN_PANJANG = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]

GENRE_INDONESIA = {
    "Action": "Aksi",
    "Adventure": "Petualangan",
    "Animation": "Animasi",
    "Comedy": "Komedi",
    "Crime": "Kriminal",
    "Documentary": "Dokumenter",
    "Family": "Keluarga",
    "Fantasy": "Fantasi",
    "History": "Sejarah",
    "Horror": "Horor",
    "Music": "Musik",
    "Mystery": "Misteri",
    "Romance": "Romantis",
    "Science Fiction": "Sci-Fi",
    "TV Movie": "Film TV",
    "War": "Perang",
}

def terjemah_genre(nama):
    return GENRE_INDONESIA.get(nama, nama)


def nama_bulan_panjang(kunci):
    return BULAN_PANJANG[int(kunci[5:7]) - 1] + " " + kunci[:4]


def bulan_berurutan(daftar_bulan):
    terakhir = sorted(daftar_bulan)[-1]
    tahun = int(terakhir[:4])
    bulan = int(terakhir[5:7])

    hasil = []
    for i in range(6):
        hasil.append(f"{tahun}-{bulan:02d}")
        bulan -= 1
        if bulan < 1:
            bulan = 12
            tahun -= 1
    hasil.reverse()
    return hasil


def tampilkan_grafik(fig):
    gambar = io.BytesIO()
    fig.savefig(gambar, format="png", transparent=True, dpi=200, bbox_inches="tight")
    st.image(gambar, width="stretch")
    plt.close(fig)


username = st.session_state["user"]
db = ambildb()

riwayat = ambil_riwayat(db, username)
semua_film = ambil_data_film(riwayat)

if len(semua_film) == 0:
    st.title("Statistik & Ekspor")
    st.info("Belum ada film di Filmku. Tambah film dulu ya!")
    st.stop()

baris = []
for film in semua_film:
    pribadi = film["pribadi"]

    nama_genre = []
    for g in film.get("genres", []):
        nama_genre.append(terjemah_genre(g["name"]))

    baris.append({
        "Judul": film.get("title", ""),
        "Genre": ", ".join(nama_genre),
        "Tahun Rilis": (film.get("release_date") or "")[:4],
        "Status Tontonan": pribadi.get("status", ""),
        "Tanggal Ditonton": pribadi.get("tgl_tonton", ""),
        "Tempat Menonton": pribadi.get("tempat", ""),
        "Rating Pribadi": pribadi.get("rating_pribadi", ""),
        "Note Pribadi": pribadi.get("catatan", ""),
    })

def aman(v):
    return "'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@") else v
for b in baris:
    b["Judul"] = aman(b["Judul"])
    b["Note Pribadi"]=aman(b["Note Pribadi"])


df = pd.DataFrame(baris)
buffer = io.BytesIO()
df.to_excel(buffer, index=False)

kolom_judul, kolom_tombol = st.columns([4, 1], vertical_alignment="center")
with kolom_judul:
    st.title("Statistik & Ekspor")
with kolom_tombol:
    st.download_button(
        "Unduh Riwayat (Excel)",
        data=buffer.getvalue(),
        file_name="riwayat_filmku.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )

sudah = []
for film in semua_film:
    if film["pribadi"]["status"] == "Sudah Ditonton":
        sudah.append(film)

per_bulan = {}
per_genre = {}
jumlah_rating = 0
banyak_rating = 0

for film in sudah:
    pribadi = film["pribadi"]

    tanggal = pribadi.get("tgl_tonton")
    if tanggal:
        bulan = tanggal[:7]
        if bulan in per_bulan:
            per_bulan[bulan] += 1
        else:
            per_bulan[bulan] = 1

    for g in film.get("genres", []):
        nama = terjemah_genre(g["name"])
        if nama in per_genre:
            per_genre[nama] += 1
        else:
            per_genre[nama] = 1

    rating = pribadi.get("rating_pribadi")
    if rating:
        jumlah_rating += rating
        banyak_rating += 1

total = len(sudah)

if banyak_rating > 0:
    rata_rata = f"{jumlah_rating / banyak_rating:.1f}"
else:
    rata_rata = "-"

if len(per_genre) > 0:
    genre_terbanyak = max(per_genre, key=per_genre.get)
else:
    genre_terbanyak = "-"

kotak1, kotak2, kotak3 = st.columns(3)
kotak1.metric("Total film ditonton", total, border=True)
kotak2.metric("Rata-rata rating pribadi", rata_rata, border=True)
kotak3.metric("Genre terbanyak", genre_terbanyak, border=True)

if len(per_bulan) == 0:
    st.info("Belum ada film berstatus Sudah Ditonton dengan tanggal tonton.")
    st.stop()

kiri, kanan = st.columns([1.15, 1])

with kiri:
    with st.container(border=True):
        st.markdown("**Film ditonton per bulan**")

        daftar_bulan = bulan_berurutan(list(per_bulan.keys()))
        banyak_tahun = len(set([b[:4] for b in daftar_bulan]))

        label_bulan = []
        daftar_jumlah = []
        for b in daftar_bulan:
            nama = BULAN_PENDEK[int(b[5:7]) - 1]
            if banyak_tahun > 1:
                nama = nama + " " + b[2:4]
            label_bulan.append(nama)
            daftar_jumlah.append(per_bulan.get(b, 0))
        def add_labels(x, y):
            for i in range(len(x)):
                plt.text(i, y[i], y[i], ha='center')
        fig1, ax1 = plt.subplots(figsize=(6, 3.8))
        add_labels(label_bulan,daftar_jumlah)
        ax1.bar(label_bulan, daftar_jumlah, width=0.8)
        ax1.spines["top"].set_visible(False)
        ax1.spines["right"].set_visible(False)
        ax1.spines["left"].set_visible(False)
        ax1.set_yticks([2,4,6,8,10])
        ax1.tick_params(axis="x", length=0, labelsize=9)
        fig1.patch.set_alpha(0)
        ax1.patch.set_alpha(0)
        tampilkan_grafik(fig1)

with kanan:
    with st.container(border=True):
        kolom_a, kolom_b = st.columns([1, 1], vertical_alignment="center")
        with kolom_a:
            st.markdown("**Genre yang ditonton**")
        with kolom_b:
            bulan_pilihan = st.selectbox(
                "Pilih bulan",
                sorted(per_bulan.keys(), reverse=True),
                format_func=nama_bulan_panjang,
                label_visibility="collapsed",
            )

        genre_bulan = {}
        for film in sudah:
            tanggal = film["pribadi"].get("tgl_tonton")
            if tanggal and tanggal[:7] == bulan_pilihan:
                for g in film.get("genres", []):
                    nama = terjemah_genre(g["name"])
                    if nama in genre_bulan:
                        genre_bulan[nama] += 1
                    else:
                        genre_bulan[nama] = 1

        if len(genre_bulan) == 0:
            st.info("Tidak ada data genre di bulan ini.")
        else:
            urut = sorted(genre_bulan.items(), key=lambda x: x[1], reverse=True)
            if len(urut) > 4:
                tampil = urut[:3]
                sisa = 0
                for nama, jumlah in urut[3:]:
                    sisa += jumlah
                tampil.append(("Lainnya", sisa))
            else:
                tampil = urut

            total_genre = 0
            for nama, jumlah in tampil:
                total_genre += jumlah

            nilai = []
            keterangan = []
            for nama, jumlah in tampil:
                nilai.append(jumlah)
                keterangan.append(f"{nama}: {jumlah / total_genre * 100:.0f}%")

            fig2, ax2 = plt.subplots(figsize=(6, 3.8))
            potongan, _ = ax2.pie(
                nilai,
                startangle=90,
                counterclock=False,
                wedgeprops={"edgecolor": "white", "linewidth": 1},
            )
            ax2.legend(
                potongan,
                keterangan,
                loc="center left",
                bbox_to_anchor=(1, 0.5),
                frameon=False,
                fontsize=9,
            )
            fig2.patch.set_alpha(0)
            tampilkan_grafik(fig2)
