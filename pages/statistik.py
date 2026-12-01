import io
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from readwrite import ambildb, ambil_riwayat
from fungsi import ambil_data_film

username = st.session_state["user"]
db = ambildb()

st.title("Statistik & Ekspor")
riwayat = ambil_riwayat(db, username)
if len(riwayat) == 0:
    st.info("Belum ada film di Filmku. Tambah film dulu ya!")
    st.stop()

semua_film = ambil_data_film(riwayat)


baris = []
for film in semua_film:
    pribadi = film["pribadi"]


    nama_genre = []
    for g in film.get("genres", []):
        nama_genre.append(g["name"])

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

df = pd.DataFrame(baris)
buffer = io.BytesIO()             
df.to_excel(buffer, index=False)  
st.download_button(
    "Unduh Riwayat (Excel)",
    data=buffer.getvalue(),
    file_name="riwayat_filmku.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)


sudah = []
for film in semua_film:
    if film["pribadi"]["status"] == "Sudah Ditonton":
        sudah.append(film)

if len(sudah) == 0:
    st.info("Belum ada film yang berstatus Sudah Ditonton.")
    st.stop()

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
        nama = g["name"]
        if nama in per_genre:
            per_genre[nama] += 1
        else:
            per_genre[nama] = 1


    rating = pribadi.get("rating_pribadi")
    if rating is not None:
        jumlah_rating += rating
        banyak_rating += 1

total = len(sudah)
if banyak_rating > 0:
    rata_rata = round(jumlah_rating / banyak_rating, 1)
else:
    rata_rata = 0

if len(per_genre) > 0:
    genre_terbanyak = max(per_genre, key=per_genre.get)
else:
    genre_terbanyak = "-"


col1, col2, col3 = st.columns(3)
col1.metric("Total film ditonton", total)
col2.metric("Rata-rata rating pribadi", rata_rata)
col3.metric("Genre terbanyak", genre_terbanyak)


kiri, kanan = st.columns(2)

with kiri:
    st.subheader("Film ditonton per bulan")
    daftar_bulan = sorted(per_bulan)
    daftar_jumlah = []
    for bulan in daftar_bulan:
        daftar_jumlah.append(per_bulan[bulan])

    fig1, ax1 = plt.subplots()
    ax1.bar(daftar_bulan, daftar_jumlah)
    ax1.set_xlabel("Bulan")
    ax1.set_ylabel("Jumlah film")
    st.pyplot(fig1)

with kanan:
    st.subheader("Genre yang ditonton")
    bulan_pilihan = st.selectbox("Pilih bulan", sorted(per_bulan))


    genre_bulan = {}
    for film in sudah:
        tanggal = film["pribadi"].get("tgl_tonton")
        if tanggal and tanggal[:7] == bulan_pilihan:
            for g in film.get("genres", []):
                nama = g["name"]
                if nama in genre_bulan:
                    genre_bulan[nama] += 1
                else:
                    genre_bulan[nama] = 1

    if len(genre_bulan) == 0:
        st.info("Tidak ada genre di bulan ini.")
    else:
        fig2, ax2 = plt.subplots()
        ax2.pie(list(genre_bulan.values()), labels=list(genre_bulan.keys()), autopct="%1.0f%%")
        st.pyplot(fig2)