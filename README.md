Proyek akhir kelas **Belajar Fundamental Analisis Data** (Dicoding) yang menggunakan [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) untuk menjawab dua pertanyaan bisnis dan ditampilkan dalam dashboard interaktif Streamlit.

- **Nama:** Naura Kanaya Putri Masruri
- **Dashboard online:** https://dashboard-brazilian-e-commerce-analysis.streamlit.app/

## Pertanyaan Bisnis (SMART)
1. Kategori produk apa yang menghasilkan revenue tertinggi (top 10) dan terendah (bottom 5) dari order *delivered*
   pada September 2016 - Agustus 2018, dan berapa persen kontribusi top 10?
2. Berapa pertumbuhan jumlah order dan revenue bulanan (MoM) selama Januari 2017 - Agustus 2018, dan bulan apa
   yang mengalami lonjakan terbesar?

Analisis lanjutan (tanpa machine learning): **RFM Analysis** dan **Geospatial Analysis** (manual grouping wilayah).

## Ringkasan Temuan
- **Kategori produk:** top 10 dari 73 kategori menyumbang **62,4%** revenue. Tiga teratas adalah
  `health_beauty`, `watches_gifts`, dan `bed_bath_table` (gabungan 25,9%).
- **Tren bulanan:** revenue tertinggi pada **November 2017** (R$ 987,8 ribu). Lonjakan persentase terbesar
  pada **Februari 2017** (+109,5%), sedangkan lonjakan nominal terbesar pada November 2017.
- **RFM:** **97,0%** pelanggan hanya membeli sekali. Segmen *Lama - Nilai Tinggi (Win-back)* menyumbang
  38,8% revenue sehingga layak menjadi target kampanye retensi.
- **Geospasial:** wilayah **Sudeste** menyumbang 65,4% revenue, dengan state **SP** sendirian 38,3%.

Rekomendasi lengkap dan insight tiap tahap ada di `notebook.ipynb`.

## Fitur Dashboard
- Filter **rentang tanggal** dan **wilayah pelanggan** pada sidebar.
- Empat tab: **Kategori Produk**, **Tren Bulanan**, **RFM Pelanggan**, dan **Geospasial**.
- Ringkasan metrik (total revenue, total order, pelanggan unik, rata-rata nilai order) dan insight di tiap tab.

## Struktur Direktori
```
submission
├───dashboard
│   ├───main_data.csv
│   ├───state_geo.csv
│   └───dashboard.py
├───data
│   ├───customers_dataset.csv
│   ├───geolocation_dataset.csv
│   ├───order_items_dataset.csv
│   ├───order_payments_dataset.csv
│   ├───order_reviews_dataset.csv
│   ├───orders_dataset.csv
│   ├───product_category_name_translation.csv
│   ├───products_dataset.csv
│   └───sellers_dataset.csv
├───notebook.ipynb
├───README.md
├───requirements.txt
└───url.txt
```

## Setup Environment
Pastikan **Python 3.11 atau lebih baru** sudah terpasang.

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
Untuk menghentikannya, tekan `Ctrl + C` di terminal.

## Menjalankan Notebook
Buka `notebook.ipynb` dari folder utama proyek (`submission`) agar path `data/` terbaca,
lalu jalankan seluruh sel secara berurutan. Notebook akan menghasilkan ulang
`dashboard/main_data.csv` dan `dashboard/state_geo.csv`.

## Dashboard Online
Tautan Streamlit Community Cloud juga tersimpan di berkas `url.txt`.