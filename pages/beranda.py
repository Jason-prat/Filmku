import streamlit as st
from fungsi import *

url='https://api.themoviedb.org/3'
api=st.secrets['TMDB_API_KEY']
st.header('Filmku')
try:
    trend=trending(url,api)
    akan_rilis=upcoming(url,api)
    kol = st.columns(2)
    with kol[0]:
        st.subheader('Trending Minggu Ini')
    with kol[1]:
        with st.container(horizontal_alignment='right'):
            ukuran_grid=pilih_ukuran('beranda')
            
    halaman(trend,'beranda_trending',ukuran_grid)
    st.divider()
    st.subheader('Akan Rilis')
    halaman(akan_rilis,'beranda_upcoming',ukuran_grid)
except requests.RequestException:
    st.error('Gagal Mengambil Data Dari TMDB, Silahkan Coba Lagi')
