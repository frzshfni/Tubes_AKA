import csv
import sys
import time
import streamlit as st
import streamlit.components.v1 as components

sys.setrecursionlimit(25000)
NAMA_FILE_CSV = "indonesian-news-title.csv"

#iteratif
def hitung_iteratif(data, kata, n):
    jumlah = 0
    i = 0
    while i < n:
        if kata in data[i].lower().split():
            jumlah = jumlah + 1
        i = i + 1
    return jumlah

#rekursif
def hitung_rekursif(data, kata, n):
    if n == 0:
        return 0
    elif kata in data[n-1].lower().split():
        return 1 + hitung_rekursif(data, kata, n-1)
    else:
        return hitung_rekursif(data, kata, n-1)

#memasukkan dataset
@st.cache_data
def load_dataset(filename):
    dataset = []
    with open(filename, mode="r", encoding="utf-8", errors="ignore") as file:
        pembaca = csv.DictReader(file)
        for baris in pembaca:
            if baris.get("title"):
                dataset.append(baris["title"])
    return dataset


#UI menggunakan streamlit
st.set_page_config(page_title="Analisis Kompleksitas Algoritma", layout="centered")
st.title("Studi perbandingan efisiensi pencocokan string pada algoritma iteratif vs rekursif")
st.caption("Sumber data: kaggle.com/datasets/ibamibrahim/indonesian-news-title")

try:
    dataset = load_dataset(NAMA_FILE_CSV)
    if not dataset:
        st.error("File CSV kosong atau kolom 'title' tidak ditemukan.")
        st.stop()
    st.success(f"Dataset siap: **{len(dataset):,}** judul berita dimuat.")
except FileNotFoundError:
    st.error(f"File `{NAMA_FILE_CSV}` tidak ditemukan di folder proyek.")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    kata_input = st.text_input(
        "Masukkan 1 kata yang dicari:",
        value="",
        placeholder="Contoh: jokowi, banjir, prabowo",
    )
with col2:
    n_input = st.number_input(
        "Masukkan jumlah judul (input size n):",
        min_value=1,
        max_value=min(3000, len(dataset)),
        value=100,
        step=10,
    )

metode = st.radio(
    "Pilih metode pencarian:",
    options=["Iteratif", "Rekursif", "Perbandingan Kedua Metode"],
    horizontal=True,
)

if st.button("Hitung", type="primary"):
    kata = kata_input.strip().lower()
    if not kata:
        st.warning("Kata kunci tidak boleh kosong.")
        st.stop()
    if len(kata.split()) > 1:
        st.warning("Masukkan 1 kata saja (tanpa spasi).")
        st.stop()

    data_uji = dataset[:n_input]

    variasi_n = [1, 10, 50, 100, 250, 500, 1000, 2000, 3000, 5000]
    daftar_n = [u for u in variasi_n if u <= len(dataset)]
    if n_input not in daftar_n:
        daftar_n.append(n_input)
        daftar_n.sort()

    st.divider()
    st.markdown('<div id="hasil-output"></div>', unsafe_allow_html=True)

    if metode == "Iteratif":
        st.header(f"Hasil Pencarian Iteratif (n = {n_input})")

        mulai = time.perf_counter()
        jumlah_cocok = hitung_iteratif(data_uji, kata, n_input)
        waktu_iter = (time.perf_counter() - mulai) * 1000

        m1, m2 = st.columns(2)
        m1.metric("Jumlah Judul yang Cocok", f"{jumlah_cocok} judul")
        m2.metric("Running Time Iteratif", f"{waktu_iter:.4f} ms")

        st.subheader(f"Tabel Running Time Iteratif (n = {n_input})")
        tabel_iter_spesifik = [{
            "Input Size (n)": n_input,
            "Iteratif (ms)": round(waktu_iter, 4),
        }]
        st.dataframe(tabel_iter_spesifik, use_container_width=True, hide_index=True)

        with st.expander("Tabel Running Time Keseluruhan Input Size (Iteratif)"):
            tabel_iter_semua = []
            for ukuran in daftar_n:
                if ukuran == n_input:
                    t_iter = waktu_iter
                else:
                    potongan = dataset[:ukuran]
                    t0 = time.perf_counter()
                    hitung_iteratif(potongan, kata, ukuran)
                    t_iter = (time.perf_counter() - t0) * 1000
                tabel_iter_semua.append({
                    "Input Size (n)": ukuran,
                    "Iteratif (ms)": round(t_iter, 4),
                })
            st.dataframe(tabel_iter_semua, use_container_width=True, hide_index=True)


    elif metode == "Rekursif":
        st.header(f"Hasil Pencarian Rekursif (n = {n_input})")

        try:
            mulai = time.perf_counter()
            jumlah_cocok = hitung_rekursif(data_uji, kata, n_input)
            waktu_rek = (time.perf_counter() - mulai) * 1000
        except RecursionError:
            st.error("Batas rekursi terlampaui. Coba perkecil nilai n.")
            st.stop()

        m1, m2 = st.columns(2)
        m1.metric("Jumlah Judul yang Cocok", f"{jumlah_cocok} judul")
        m2.metric("Running Time Rekursif", f"{waktu_rek:.4f} ms")

        st.subheader(f"Tabel Running Time Rekursif (n = {n_input})")
        tabel_rek_spesifik = [{
            "Input Size (n)": n_input,
            "Rekursif (ms)": round(waktu_rek, 4),
        }]
        st.dataframe(tabel_rek_spesifik, use_container_width=True, hide_index=True)

        with st.expander("Tabel Running Time Keseluruhan Input Size (Rekursif)"):
            tabel_rek_semua = []
            for ukuran in daftar_n:
                if ukuran == n_input:
                    t_rek = waktu_rek
                else:
                    potongan = dataset[:ukuran]
                    try:
                        t0 = time.perf_counter()
                        hitung_rekursif(potongan, kata, ukuran)
                        t_rek = (time.perf_counter() - t0) * 1000
                    except RecursionError:
                        t_rek = None
                tabel_rek_semua.append({
                    "Input Size (n)": ukuran,
                    "Rekursif (ms)": round(t_rek, 4) if t_rek is not None else None,
                })
            st.dataframe(tabel_rek_semua, use_container_width=True, hide_index=True)

    else:
        st.header(f"Perbandingan Iteratif vs Rekursif (n = {n_input})")

        mulai = time.perf_counter()
        jumlah_iter = hitung_iteratif(data_uji, kata, n_input)
        waktu_iter = (time.perf_counter() - mulai) * 1000

        try:
            mulai = time.perf_counter()
            jumlah_rek = hitung_rekursif(data_uji, kata, n_input)
            waktu_rek = (time.perf_counter() - mulai) * 1000
        except RecursionError:
            st.error("Batas rekursi terlampaui. Coba perkecil nilai n.")
            st.stop()

        if jumlah_iter != jumlah_rek:
            st.warning(f"Perhatian: hasil iteratif ({jumlah_iter}) dan rekursif ({jumlah_rek}) berbeda.")

        m1, m2, m3 = st.columns(3)
        m1.metric("Jumlah Judul yang Cocok", f"{jumlah_iter} judul")
        m2.metric("Running Time Iteratif", f"{waktu_iter:.4f} ms")
        m3.metric("Running Time Rekursif", f"{waktu_rek:.4f} ms")

        st.subheader(f"Tabel Perbandingan Running Time (n = {n_input})")
        tabel_banding_spesifik = [{
            "Input Size (n)": n_input,
            "Iteratif (ms)": round(waktu_iter, 4),
            "Rekursif (ms)": round(waktu_rek, 4),
        }]
        st.dataframe(tabel_banding_spesifik, use_container_width=True, hide_index=True)

        st.subheader(f"Grafik Perbandingan Running Time (n = {n_input})")
        st.bar_chart(
            tabel_banding_spesifik,
            x="Input Size (n)",
            y=["Iteratif (ms)", "Rekursif (ms)"],
            color=["#FFB3C6", "#A0C4FF"],
            stack=False,
        )

        with st.expander("Tabel & Grafik Perbandingan Keseluruhan Input Size"):
            tabel_banding_semua = []
            for ukuran in daftar_n:
                if ukuran == n_input:
                    t_iter = waktu_iter
                    t_rek = waktu_rek
                else:
                    potongan = dataset[:ukuran]

                    t0 = time.perf_counter()
                    hitung_iteratif(potongan, kata, ukuran)
                    t_iter = (time.perf_counter() - t0) * 1000

                    try:
                        t0 = time.perf_counter()
                        hitung_rekursif(potongan, kata, ukuran)
                        t_rek = (time.perf_counter() - t0) * 1000
                    except RecursionError:
                        t_rek = None 

                tabel_banding_semua.append({
                    "Input Size (n)": ukuran,
                    "Iteratif (ms)": round(t_iter, 4),
                    "Rekursif (ms)": round(t_rek, 4) if t_rek is not None else None,
                })

            st.dataframe(tabel_banding_semua, use_container_width=True, hide_index=True)
            st.line_chart(
                tabel_banding_semua,
                x="Input Size (n)",
                y=["Iteratif (ms)", "Rekursif (ms)"],
                color=["#FFB3C6", "#A0C4FF"],
            )

    components.html(
        """
        <script>
            setTimeout(function() {
                const target = window.parent.document.getElementById("hasil-output");
                if (target) {
                    target.scrollIntoView({ behavior: "smooth", block: "start" });
                }
            }, 150);
        </script>
        """,
        height=0,
    )