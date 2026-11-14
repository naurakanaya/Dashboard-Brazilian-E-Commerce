# Proyek Analisis Data: E-Commerce Public Dataset (Olist) 🛒

Proyek akhir kelas **Belajar Fundamental Analisis Data** (Dicoding).
Analisis memakai [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
untuk menjawab dua pertanyaan bisnis dan ditampilkan dalam dashboard interaktif Streamlit.

## Pertanyaan Bisnis
1. Kategori produk apa yang menghasilkan revenue tertinggi (top 10) dan terendah (bottom 5) dari order *delivered*
   pada September 2016 - Agustus 2018, dan berapa persen kontribusi top 10?
2. Berapa pertumbuhan jumlah order dan revenue bulanan (MoM) selama Januari 2017 - Agustus 2018, dan bulan apa
   yang mengalami lonjakan terbesar?

Analisis lanjutan: **RFM Analysis** dan **Geospatial Analysis** (manual grouping wilayah).

## Struktur Direktori
```
submission
├───dashboard
│   ├───main_data.csv
│   ├───state_geo.csv
│   └───dashboard.py
├───data
│   └───*.csv  (dataset Olist)
├───notebook.ipynb
├───README.md
├───requirements.txt
└───url.txt
```

## Setup Environment
Pastikan Python 3.9+ sudah terpasang.

```
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Menjalankan Dashboard
Jalankan dari folder utama proyek (`submission`):

```
streamlit run dashboard/dashboard.py
```

Dashboard akan terbuka otomatis di browser pada `http://localhost:8501`.

## Dashboard Online
Tautan Streamlit Community Cloud ada di berkas `url.txt`.