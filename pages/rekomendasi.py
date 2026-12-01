import json
import streamlit as st
from google import genai
from fungsi import *
from readwrite import *

OPSI = [3, 4, 5]


NAMA_MODEL = "gemini-3.8-flash"


def ambil_film_ditonton():
    db = ambildb()
    riwayat = ambil_riwayat(db, st.session_state["user"])
    data_film = ambil_data_film(riwayat)

    daftar = []
    for film in data_film:
        pribadi = film["pribadi"]
        judul = film.get("title")
        if judul and pribadi.get("status") == "Sudah Ditonton":
            rating = pribadi.get("rating_pribadi")
            if rating:
                daftar.append(f"{judul} (rating pribadi {rating}/10)")
            else:
                daftar.append(judul)
    return daftar


def tanya_gemini(keinginan, sudah_ditonton):
    client = genai.Client(api_key=st.secrets["GEMINI_API_AI"])

    prompt = f"""
Kamu adalah asisten rekomendasi film.

Keinginan pengguna: {keinginan}

Film yang sudah ditonton pengguna (jangan direkomendasikan lagi, pakai untuk memahami seleranya):
{sudah_ditonton}

Berikan 8 rekomendasi film. Balas HANYA dalam format JSON berupa list.
Setiap item punya key: "judul" (judul asli film), "tahun" (tahun rilis), "alasan".
Tulis "alasan" dalam bahasa Indonesia, maksimal 2 kalimat.
"""
    respons = client.models.generate_content(
        model=NAMA_MODEL,
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )

    data = json.loads(respons.text)
    if isinstance(data, dict):
        data = list(data.values())[0]
    return data

    


def cocokkan_tmdb(daftar_rekomendasi):
    
    film_tmdb = []
    alasan = []
    id_terpakai = []

    for rek in daftar_rekomendasi:
        hasil = cari_film(url, api, rek["judul"], 1)
        if len(hasil) == 0:
            continue


        pilihan = hasil[0]
        for h in hasil:
            if (h.get("release_date") or "")[:4] == str(rek.get("tahun")):
                pilihan = h
                break

        if pilihan["id"] not in id_terpakai:
            id_terpakai.append(pilihan["id"])
            film_tmdb.append(pilihan)
            alasan.append((rek["judul"], rek.get("alasan", "")))

    return film_tmdb, alasan



st.header("Rekomendasi AI")
st.caption("Ceritakan film seperti apa yang kamu mau, nanti Gemini kasih rekomendasi.")

if "ukuran" not in st.session_state:
    st.session_state["ukuran"] = 4

keinginan = st.text_area(
    "Film seperti apa yang ingin kamu tonton?",
    placeholder="Contoh: film sci-fi tentang waktu, tidak terlalu seram",
)

if st.button("Minta rekomendasi", type="primary"):
    if keinginan.strip() == "":
        st.warning("Tulis dulu film seperti apa yang kamu mau.")
    else:
        with st.spinner("Gemini lagi mikir..."):
            try:
                sudah_ditonton = ambil_film_ditonton()
                rekomendasi = tanya_gemini(keinginan, sudah_ditonton)
                film_tmdb, alasan = cocokkan_tmdb(rekomendasi)


                st.session_state["rekom_film"] = film_tmdb
                st.session_state["rekom_alasan"] = alasan
                st.session_state["hal_rekomendasi"] = 1
            except Exception as e:
                st.error(f"Gagal minta rekomendasi: {e}")

film_rekom = st.session_state.get("rekom_film", [])

if len(film_rekom) > 0:
    ukuran = st.selectbox(
        "Ukuran Grid",
        options=OPSI,
        index=OPSI.index(st.session_state["ukuran"]),
        width=150,
    )
    st.session_state["ukuran"] = ukuran

    halaman(film_rekom, "rekomendasi", ukuran)

    st.subheader("Kenapa film ini cocok?")
    for judul, isi_alasan in st.session_state["rekom_alasan"]:
        st.markdown(f"**{judul}**: {isi_alasan}")
elif "rekom_film" in st.session_state:
    st.info("Tidak ada film yang cocok ditemukan di TMDB. Coba ubah deskripsinya.")