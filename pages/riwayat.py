
from fungsi import *
from readwrite import *
st.title('Riwayat Tontonan')
db=ambildb()
user=ambil_riwayat(db,st.session_state.user)
# with st.spinner('Memuat Rwayat...'):
data_film=ambil_data_film(user)
kolom=st.columns([50,40],vertical_alignment='bottom',gap='xxsmall')
with kolom[0]:
    q=st.text_input('Cari',placeholder='Cari judul, genre, tahun, atau rating')
with kolom[1]:
    with st.container(horizontal=True,vertical_alignment='bottom'):
        kol=st.columns([3.3,3,3,2,2],vertical_alignment='bottom')
        with kol[0]:
            urut=st.selectbox(label='Urutkan',options=['Judul','Rating','Tahun','Tanggal Ditonton'],width='stretch')
        with kol[1]:
            desc=st.toggle('Descending',value=False)
        with kol[2]:
            stats=st.selectbox(label='Status',options=['Semua Status','Sudah Ditonton','Sedang Ditonton','Ingin Ditonton'],width='stretch')
        with kol[3]:
            favorit=st.checkbox('Favorit',width='stretch') 
        with kol[4]:
            ukuran_grid=pilih_ukuran('riwayat')
if urut == 'Rating':
    data_film=sorting(data_film, key_rating,desc)
elif urut =='Judul':
    data_film=sorting(data_film,key_judul,desc)
elif urut=='Tahun':
    data_film=sorting(data_film,key_tahun,desc)
else:
    data_film=sorting(data_film,key_tanggal,desc)
if stats in ['Sudah Ditonton','Sedang Ditonton','Ingin Ditonton']:
    data_film=status(data_film,stats)
if favorit:
    data_film=key_favorit(data_film)
# st.write(st.session_state)
if q.strip():
    query = q.strip().lower()
    film=[]
    for i in data_film:
        if cari(i,query):
            film.append(i)
    data_film=film
if len(data_film)==0:
    st.info('Tidak ada film ditemukan')
else:
    halaman(data_film,'riwayat',ukuran_grid)