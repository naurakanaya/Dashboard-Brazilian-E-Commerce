import os
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="Dashboard E-Commerce Olist", page_icon="🛒", layout="wide")
sns.set_style("whitegrid")
plt.rcParams["axes.titleweight"] = "bold"
plt.rcParams["axes.titlesize"] = 13

WARNA = {"utama": "#0F766E", "sorot": "#F59E0B", "netral": "#CBD5E1", "bahaya": "#BE123C"}
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

st.markdown(
    """
    <style>
    .block-container {max-width: 1150px; padding-top: 2rem; padding-bottom: 3rem;
                      margin-left: auto; margin-right: auto;}
    [data-testid="stMetric"] {border: 1px solid rgba(128,128,128,.25); border-radius: 12px;
                              padding: 14px 18px; background: rgba(15,118,110,.06);}
    [data-testid="stMetricLabel"] p {font-size: .85rem; opacity: .8;}
    button[data-baseweb="tab"] {font-size: 1rem; padding: 10px 18px;}
    h1 {margin-bottom: 0;}
    .st-key-kartu_grafik img, .st-key-kartu_wilayah img, .st-key-kartu_peta img {
        width: 100%; object-fit: contain; background: #ffffff; border-radius: 8px;}
    .st-key-kartu_grafik img {height: 410px;}
    .st-key-kartu_wilayah img, .st-key-kartu_peta img {height: 400px;}
    </style>
    """,
    unsafe_allow_html=True,
)


def tampilkan(fig):
    """Tampilkan grafik lalu tutup figure agar memori tidak menumpuk."""
    st.pyplot(fig)
    plt.close(fig)


@st.cache_data
def load_data():
    main = pd.read_csv(os.path.join(BASE_DIR, "main_data.csv"),
                       parse_dates=["order_purchase_timestamp"])
    geo = pd.read_csv(os.path.join(BASE_DIR, "state_geo.csv"))
    return main, geo


df_all, df_geo = load_data()
TGL_MIN = df_all.order_purchase_timestamp.min().date()
TGL_MAX = df_all.order_purchase_timestamp.max().date()
SEMUA_WILAYAH = sorted(df_all.wilayah.unique())

if "applied" not in st.session_state:
    st.session_state.applied = {"tgl": (TGL_MIN, TGL_MAX), "wilayah": list(SEMUA_WILAYAH)}
    st.session_state.tgl_error = False
    for w in SEMUA_WILAYAH:
        st.session_state[f"wil_{w}"] = True
    st.session_state.in_tgl = (TGL_MIN, TGL_MAX)


def terapkan_filter():
    tgl = st.session_state.in_tgl
    if isinstance(tgl, (tuple, list)) and len(tgl) == 2:
        st.session_state.applied["tgl"] = (tgl[0], tgl[1])
        st.session_state.tgl_error = False
    else:
        st.session_state.tgl_error = True
    st.session_state.applied["wilayah"] = [w for w in SEMUA_WILAYAH if st.session_state[f"wil_{w}"]]


def reset_filter():
    st.session_state.in_tgl = (TGL_MIN, TGL_MAX)
    for w in SEMUA_WILAYAH:
        st.session_state[f"wil_{w}"] = True
    st.session_state.applied = {"tgl": (TGL_MIN, TGL_MAX), "wilayah": list(SEMUA_WILAYAH)}
    st.session_state.tgl_error = False

with st.sidebar:
    st.title("Olist Dashboard")
    st.caption("Proyek Analisis Data · E-Commerce Public Dataset")
    st.divider()

    with st.form("form_filter", border=False):
        st.markdown("**Rentang tanggal order**")
        st.date_input("Rentang tanggal", min_value=TGL_MIN, max_value=TGL_MAX,
                      key="in_tgl", label_visibility="collapsed")

        st.markdown("**Wilayah pelanggan**")
        for w in SEMUA_WILAYAH:
            st.checkbox(w, key=f"wil_{w}")

        st.form_submit_button("🔍 Terapkan Filter", type="primary",
                              width="stretch", on_click=terapkan_filter)
        st.form_submit_button("↺ Reset", width="stretch", on_click=reset_filter)

    if st.session_state.tgl_error:
        st.warning("Pilih tanggal awal **dan** tanggal akhir, lalu klik Terapkan Filter.")

    st.divider()
    st.caption("Sumber data: Brazilian E-Commerce Public Dataset by Olist. "
               "Hanya order berstatus *delivered*. Revenue = jumlah harga item (tanpa ongkir).")

tgl_awal, tgl_akhir = st.session_state.applied["tgl"]
wilayah_aktif = st.session_state.applied["wilayah"]

df = df_all[
    df_all.order_purchase_timestamp.dt.date.between(tgl_awal, tgl_akhir)
    & df_all.wilayah.isin(wilayah_aktif)
]

st.title("Dashboard Analisis E-Commerce Olist")
st.caption(f"Periode: **{tgl_awal:%d %b %Y} - {tgl_akhir:%d %b %Y}**  ·  "
           f"Wilayah: **{', '.join(wilayah_aktif) if wilayah_aktif else '-'}**")

if df.empty:
    st.warning("Tidak ada data untuk filter yang dipilih. Centang minimal satu wilayah atau ubah "
               "rentang tanggal, lalu klik **Terapkan Filter**.")
    st.stop()

total_rev = df.revenue.sum()
total_order = df.order_id.nunique()
total_pelanggan = df.customer_unique_id.nunique()

st.write("")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"R$ {total_rev / 1e6:,.2f} jt")
c2.metric("Total Order", f"{total_order:,}")
c3.metric("Pelanggan Unik", f"{total_pelanggan:,}")
c4.metric("Rata-rata Nilai Order", f"R$ {total_rev / total_order:,.2f}")
st.write("")

tab1, tab2, tab3, tab4 = st.tabs(
    ["📦 Kategori Produk", "📈 Tren Bulanan", "👥 RFM Pelanggan", "🗺️ Geospasial"]
)

with tab1:
    st.subheader("Kategori produk dengan revenue tertinggi dan terendah")

    rank = (df[df.kategori != "unknown"]
            .groupby("kategori", as_index=False)
            .agg(revenue=("revenue", "sum"), jumlah_order=("order_id", "nunique"))
            .sort_values("revenue", ascending=False, ignore_index=True))

    if len(rank) < 15:
        st.warning("Data terlalu sedikit untuk menampilkan top 10 dan bottom 5 kategori. "
                   "Perluas filter pada sidebar.")
    else:
        rank["kontribusi_pct"] = rank.revenue / total_rev * 100
        rank["kumulatif_pct"] = rank.kontribusi_pct.cumsum()
        top10 = rank.head(10)
        bottom5 = rank.tail(5).sort_values("revenue", ignore_index=True)
        top10_share = top10.kontribusi_pct.sum()
        top3_share = top10.kontribusi_pct.head(3).sum()

        m1, m2, m3 = st.columns(3)
        m1.metric("Kontribusi Top 10", f"{top10_share:.1f}%")
        m2.metric("Kategori Teratas", top10.kategori.iloc[0])
        m3.metric("Kategori Diperingkat", f"{len(rank)}")

        with st.container(border=True):
            pos = np.arange(len(top10))
            fig, ax = plt.subplots(figsize=(11, 5.2))
            bars = ax.bar(pos, top10.revenue / 1e6, color=[WARNA["sorot"]] * 3 + [WARNA["utama"]] * 7)
            ax.bar_label(bars, labels=[f"{v:.2f}" for v in top10.revenue / 1e6], padding=3, fontsize=9)
            ax.set_xticks(pos)
            ax.set_xticklabels(top10.kategori, rotation=35, ha="right")
            ax.set_ylabel("Total revenue (juta R$)")
            ax.set_ylim(0, top10.revenue.max() / 1e6 * 1.12)
            ax.set_title("Pareto top 10 kategori: bar = revenue, garis = kontribusi kumulatif")
            ax2 = ax.twinx()
            ax2.plot(pos, top10.kumulatif_pct, color=WARNA["bahaya"], marker="o", linewidth=2)
            ax2.set_ylim(0, 100)
            ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
            ax2.set_ylabel("Kontribusi kumulatif")
            ax2.grid(False)
            ax2.annotate(f"Top 10 = {top10_share:.1f}%", (pos[-1], top10.kumulatif_pct.iloc[-1]),
                         xytext=(-70, 12), textcoords="offset points",
                         fontweight="bold", color=WARNA["bahaya"])
            plt.tight_layout()
            tampilkan(fig)

        TINGGI_KARTU = 462  
        col_a, col_b = st.columns(2)
        with col_a:
            with st.container(border=True, height=TINGGI_KARTU, key="kartu_grafik"):
                y = np.arange(len(bottom5))
                fig, ax = plt.subplots(figsize=(6, 4.35))
                ax.hlines(y, 0, bottom5.revenue / 1e3, color=WARNA["netral"], linewidth=3)
                ax.plot(bottom5.revenue / 1e3, y, "o", color=WARNA["bahaya"], markersize=11)
                for yi, v in zip(y, bottom5.revenue / 1e3):
                    ax.text(v + bottom5.revenue.max() / 1e3 * 0.05, yi, f"R$ {v:.2f} rb", va="center")
                ax.set_yticks(y)
                ax.set_yticklabels(bottom5.kategori)
                ax.set_xlim(0, bottom5.revenue.max() / 1e3 * 1.45)
                ax.set_xlabel("Total revenue (ribu R$)")
                ax.set_title("5 kategori dengan revenue terendah")
                plt.tight_layout()
                tampilkan(fig)
        with col_b:
            with st.container(border=True, height=TINGGI_KARTU):
                st.markdown("**Tabel top 10 kategori**")
                tampil = top10[["kategori", "revenue", "jumlah_order", "kontribusi_pct"]].copy()
                tampil["revenue"] = tampil.revenue.round(0).astype(int)
                tampil.columns = ["Kategori", "Revenue (R$)", "Order", "Porsi (%)"]
                st.dataframe(tampil, hide_index=True, height=366,
                             column_config={
                                 "Revenue (R$)": st.column_config.NumberColumn(format="localized"),
                                 "Porsi (%)": st.column_config.NumberColumn(format="%.2f"),
                             })

        st.info(f"**Insight:** Top 10 dari {len(rank)} kategori menyumbang **{top10_share:.1f}%** revenue. "
                f"Tiga teratas (`{'`, `'.join(top10.kategori.head(3))}`) menyumbang {top3_share:.1f}%. "
                "Peringkat revenue tidak selalu sama dengan volume order, karena kategori berharga "
                "tinggi bisa unggul meski ordernya lebih sedikit.")

with tab2:
    st.subheader("Pertumbuhan order dan revenue bulanan (Month-over-Month)")

    bulanan = (df[df.order_purchase_timestamp >= "2017-01-01"]
               .groupby("bulan")
               .agg(jumlah_order=("order_id", "nunique"), revenue=("revenue", "sum")))

    if len(bulanan) < 2:
        st.warning("Perlu minimal 2 bulan data (mulai Januari 2017) untuk menghitung pertumbuhan MoM.")
    else:
        bulanan["growth_order"] = bulanan.jumlah_order.pct_change() * 100
        bulanan["growth_revenue"] = bulanan.revenue.pct_change() * 100
        bulanan["selisih_revenue"] = bulanan.revenue.diff()
        mom = bulanan.dropna()

        bulan_puncak = bulanan.revenue.idxmax()
        lonjak_pct = mom.growth_revenue.idxmax()
        lonjak_nom = mom.selisih_revenue.idxmax()
        bulan_negatif = mom[mom.growth_revenue < 0].index.tolist()

        m1, m2, m3 = st.columns(3)
        m1.metric("Bulan Revenue Tertinggi", bulan_puncak,
                  f"R$ {bulanan.revenue.max() / 1e3:,.0f} rb", delta_color="off")
        m2.metric("Lonjakan % Terbesar", lonjak_pct, f"+{mom.growth_revenue.max():.1f}%")
        m3.metric("Lonjakan Nominal Terbesar", lonjak_nom,
                  f"+R$ {mom.selisih_revenue.max() / 1e3:,.0f} rb")

        nama_bulan = list(bulanan.index)
        pos = np.arange(len(bulanan))
        ip = nama_bulan.index(bulan_puncak)
        nilai_puncak = bulanan.revenue.max() / 1e3

        with st.container(border=True):
            fig, ax = plt.subplots(figsize=(11, 4.6))
            ax.fill_between(pos, bulanan.revenue / 1e3, color=WARNA["utama"], alpha=0.2)
            ax.plot(pos, bulanan.revenue / 1e3, color=WARNA["utama"], linewidth=2.5, marker="o")
            ax.scatter(ip, nilai_puncak, color=WARNA["sorot"], s=130, zorder=5)
            ax.annotate(f"Puncak {bulan_puncak}\nR$ {nilai_puncak:,.0f} rb", xy=(ip, nilai_puncak),
                        xytext=(-25, 0), textcoords="offset points", ha="right", va="center",
                        fontsize=10, fontweight="bold", arrowprops=dict(arrowstyle="->", color="black"))
            ax.set_ylim(0, nilai_puncak * 1.15)
            ax.set_xticks(pos)
            ax.set_xticklabels(nama_bulan, rotation=45, ha="right")
            ax.set_ylabel("Revenue (ribu R$)")
            ax.set_title("Revenue bulanan")
            plt.tight_layout()
            tampilkan(fig)

        with st.container(border=True):
            fig, ax = plt.subplots(figsize=(11, 5))
            ax.axhline(0, color="black", linewidth=0.8)
            ax.plot(pos, bulanan.growth_order, color=WARNA["netral"], marker="s", linewidth=2,
                    label="Jumlah order")
            ax.plot(pos, bulanan.growth_revenue, color=WARNA["sorot"], marker="o", linewidth=2.5,
                    label="Revenue")
            i_pct, i_nom = nama_bulan.index(lonjak_pct), nama_bulan.index(lonjak_nom)
            ax.scatter([i_pct, i_nom], bulanan.growth_revenue.iloc[[i_pct, i_nom]],
                       color=WARNA["bahaya"], s=120, zorder=5)
            ax.annotate(f"Lonjakan % terbesar\n{lonjak_pct}: +{mom.growth_revenue.max():.0f}%",
                        xy=(i_pct, bulanan.growth_revenue.iloc[i_pct]), xytext=(35, -5),
                        textcoords="offset points", va="center", fontsize=10, fontweight="bold",
                        arrowprops=dict(arrowstyle="->", color="black"))
            if i_nom != i_pct:
                ax.annotate(f"Lonjakan nominal terbesar\n{lonjak_nom} (+R$ {mom.selisih_revenue.max() / 1e3:,.0f} rb)",
                            xy=(i_nom, bulanan.growth_revenue.iloc[i_nom]), xytext=(30, 25),
                            textcoords="offset points", va="center", fontsize=10, fontweight="bold",
                            arrowprops=dict(arrowstyle="->", color="black"))
            ax.yaxis.set_major_formatter(mtick.PercentFormatter())
            ax.set_ylabel("Pertumbuhan MoM")
            ax.set_xticks(pos)
            ax.set_xticklabels(nama_bulan, rotation=45, ha="right")
            ax.set_title("Pertumbuhan Month-over-Month (bulan pertama tidak punya pembanding)")
            ax.legend(frameon=False)
            plt.tight_layout()
            tampilkan(fig)

        with st.expander("Lihat tabel data bulanan"):
            tabel = bulanan.rename(columns={
                "jumlah_order": "Jumlah Order", "revenue": "Revenue (R$)",
                "growth_order": "MoM Order (%)", "growth_revenue": "MoM Revenue (%)",
                "selisih_revenue": "Selisih Revenue (R$)"})
            st.dataframe(tabel.round(1))

        st.info(f"**Insight:** Revenue tertinggi terjadi pada **{bulan_puncak}** "
                f"(R$ {nilai_puncak:,.0f} rb). Lonjakan persentase terbesar ada pada **{lonjak_pct}** "
                f"(+{mom.growth_revenue.max():.1f}%), yang bisa berasal dari basis yang masih kecil, "
                f"sedangkan lonjakan nominal terbesar ada pada **{lonjak_nom}** "
                f"(+R$ {mom.selisih_revenue.max() / 1e3:,.0f} rb). "
                f"Terdapat {len(bulan_negatif)} bulan dengan MoM revenue negatif. "
                "Siapkan stok dan kampanye sebelum bulan-bulan lonjakan.")

with tab3:
    st.subheader("Segmentasi pelanggan dengan RFM Analysis")
    st.caption("Recency = hari sejak order terakhir, Frequency = jumlah order, Monetary = total belanja. "
               "Segmentasi memakai manual grouping dengan batas median recency dan monetary.")

    tgl_acuan = df.order_purchase_timestamp.max() + pd.Timedelta(days=1)
    rfm = (df.groupby("customer_unique_id")
           .agg(terakhir=("order_purchase_timestamp", "max"),
                frekuensi=("order_id", "nunique"),
                monetary=("revenue", "sum"))
           .reset_index())
    rfm["recency"] = (tgl_acuan - rfm.terakhir).dt.days

    med_r, med_m = rfm.recency.median(), rfm.monetary.median()
    kondisi = [
        rfm.frekuensi >= 2,
        (rfm.recency <= med_r) & (rfm.monetary >= med_m),
        (rfm.recency <= med_r),
        (rfm.monetary >= med_m),
    ]
    label = ["Pelanggan Repeat", "Baru - Nilai Tinggi", "Baru - Nilai Rendah",
             "Lama - Nilai Tinggi (Win-back)"]
    rfm["segmen"] = np.select(kondisi, label, default="Lama - Nilai Rendah")

    ringkas = (rfm.groupby("segmen")
               .agg(pelanggan=("customer_unique_id", "count"), revenue=("monetary", "sum"),
                    rata_recency=("recency", "mean"), rata_monetary=("monetary", "mean")))
    ringkas["pct_pelanggan"] = ringkas.pelanggan / ringkas.pelanggan.sum() * 100
    ringkas["pct_revenue"] = ringkas.revenue / ringkas.revenue.sum() * 100
    ringkas = ringkas.sort_values("pct_revenue", ascending=False)

    pct_sekali = (rfm.frekuensi == 1).mean()

    m1, m2, m3 = st.columns(3)
    m1.metric("Median Recency", f"{med_r:.0f} hari")
    m2.metric("Median Monetary", f"R$ {med_m:,.2f}")
    m3.metric("Pelanggan Beli 1 Kali", f"{pct_sekali:.1%}")

    with st.container(border=True):
        plot_df = (ringkas.reset_index()
                   .melt(id_vars="segmen", value_vars=["pct_pelanggan", "pct_revenue"],
                         var_name="metrik", value_name="persen"))
        plot_df["metrik"] = plot_df.metrik.map({"pct_pelanggan": "% pelanggan", "pct_revenue": "% revenue"})

        fig, ax = plt.subplots(figsize=(11, 5))
        sns.barplot(data=plot_df, y="segmen", x="persen", hue="metrik",
                    palette=[WARNA["netral"], WARNA["utama"]], ax=ax)
        for c in ax.containers:
            ax.bar_label(c, fmt="%.1f%%", padding=3, fontsize=9)
        ax.set_xlim(0, plot_df.persen.max() * 1.2)
        ax.set_xlabel("Persentase (%)")
        ax.set_ylabel("")
        ax.set_title("Proporsi pelanggan vs kontribusi revenue per segmen RFM")
        ax.legend(title="", frameon=False)
        plt.tight_layout()
        tampilkan(fig)

    with st.container(border=True):
        st.markdown("**Ringkasan segmen**")
        tampil = ringkas.reset_index().rename(columns={
            "segmen": "Segmen", "pelanggan": "Pelanggan", "revenue": "Revenue (R$)",
            "rata_recency": "Rata-rata Recency (hari)", "rata_monetary": "Rata-rata Monetary (R$)",
            "pct_pelanggan": "% Pelanggan", "pct_revenue": "% Revenue"})
        st.dataframe(tampil.round(1), hide_index=True)

    seg_tinggi = ringkas.loc[ringkas.index.isin(["Baru - Nilai Tinggi", "Lama - Nilai Tinggi (Win-back)"])]
    teks = (f"**Insight:** **{pct_sekali:.1%}** pelanggan hanya membeli sekali. "
            f"Dua segmen bernilai tinggi (Baru dan Win-back) berisi {seg_tinggi.pct_pelanggan.sum():.1f}% "
            f"pelanggan tetapi menyumbang {seg_tinggi.pct_revenue.sum():.1f}% revenue.")
    if "Lama - Nilai Tinggi (Win-back)" in ringkas.index:
        wb = ringkas.loc["Lama - Nilai Tinggi (Win-back)"]
        teks += (f" Segmen win-back berisi {int(wb.pelanggan):,} pelanggan "
                 f"({wb.pct_revenue:.1f}% revenue) yang rata-rata sudah {wb.rata_recency:.0f} hari tidak "
                 "berbelanja, sehingga layak dijadikan target kampanye retensi.")
    st.info(teks)

with tab4:
    st.subheader("Sebaran revenue per wilayah dan state")

    per_state = (df.groupby(["customer_state", "wilayah"], as_index=False)
                 .agg(pelanggan=("customer_unique_id", "nunique"), revenue=("revenue", "sum"))
                 .merge(df_geo, on="customer_state", how="left"))
    per_state["pct_revenue"] = per_state.revenue / per_state.revenue.sum() * 100
    per_state["revenue_juta"] = per_state.revenue / 1e6
    per_state["revenue_per_pelanggan"] = per_state.revenue / per_state.pelanggan

    per_wilayah = (per_state.groupby("wilayah")
                   .agg(revenue=("revenue", "sum"), pelanggan=("pelanggan", "sum"))
                   .assign(pct_revenue=lambda d: d.revenue / d.revenue.sum() * 100,
                           rev_per_pelanggan=lambda d: d.revenue / d.pelanggan)
                   .sort_values("revenue", ascending=False))

    TINGGI_GEO = 452  
    col_a, col_b = st.columns([2, 3])
    with col_a:
        with st.container(border=True, height=TINGGI_GEO, key="kartu_wilayah"):
            fig, ax = plt.subplots(figsize=(5.5, 5.0))
            sns.barplot(x=per_wilayah.pct_revenue, y=per_wilayah.index, orient="h",
                        color=WARNA["utama"], ax=ax)
            ax.bar_label(ax.containers[0], fmt="%.1f%%", padding=3)
            ax.set_xlim(0, per_wilayah.pct_revenue.max() * 1.25)
            ax.set_xlabel("Kontribusi terhadap total revenue (%)")
            ax.set_ylabel("")
            ax.set_title("Revenue per wilayah")
            plt.tight_layout()
            tampilkan(fig)
    with col_b:
        with st.container(border=True, height=TINGGI_GEO, key="kartu_peta"):
            fig, ax = plt.subplots(figsize=(7.5, 5.0))
            urutan_wilayah = sorted(per_state.wilayah.unique())
            warna_wilayah = dict(zip(urutan_wilayah, sns.color_palette(n_colors=len(urutan_wilayah))))
            sns.scatterplot(data=per_state, x="lon", y="lat", size="revenue_juta", hue="wilayah",
                            hue_order=urutan_wilayah, palette=warna_wilayah,
                            sizes=(40, 1500), alpha=0.75, edgecolor="black", ax=ax, legend=False)
            for _, r in per_state.nlargest(5, "revenue").iterrows():
                ax.annotate(r.customer_state, (r.lon, r.lat), xytext=(6, 6),
                            textcoords="offset points", fontweight="bold")
            # legenda warna wilayah saja (legenda ukuran bubble dihapus agar tidak menutupi titik)
            handles = [Line2D([0], [0], marker="o", linestyle="", markersize=8,
                              markerfacecolor=warna_wilayah[w], markeredgecolor="black", label=w)
                       for w in urutan_wilayah]
            ax.legend(handles=handles, title="Wilayah", loc="lower left", fontsize=8, frameon=True)
            ax.set_xlabel("Longitude")
            ax.set_ylabel("Latitude")
            ax.set_title("Peta bubble revenue per state (ukuran = revenue)")
            plt.tight_layout()
            tampilkan(fig)

    with st.container(border=True):
        st.markdown("**5 state dengan revenue tertinggi**")
        top_state = per_state.nlargest(5, "revenue")[
            ["customer_state", "wilayah", "pelanggan", "revenue", "pct_revenue", "revenue_per_pelanggan"]]
        top_state.columns = ["State", "Wilayah", "Pelanggan", "Revenue (R$)", "% Revenue",
                             "Revenue/Pelanggan (R$)"]
        st.dataframe(top_state.round(1), hide_index=True)

    w_top = per_wilayah.index[0]
    s_top = per_state.nlargest(1, "revenue").iloc[0]
    w_nilai = per_wilayah.rev_per_pelanggan.idxmax()
    st.info(f"**Insight:** Wilayah **{w_top}** menyumbang {per_wilayah.pct_revenue.iloc[0]:.1f}% revenue, "
            f"dengan state **{s_top.customer_state}** sebagai kontributor terbesar "
            f"({s_top.pct_revenue:.1f}%). Revenue per pelanggan tertinggi ada di wilayah **{w_nilai}** "
            f"(R$ {per_wilayah.rev_per_pelanggan.max():,.0f}), sehingga wilayah dengan jumlah pelanggan "
            "lebih kecil tetap layak dijajaki lewat promosi dan opsi pengiriman yang lebih luas.")

st.caption("Proyek Analisis Data · Brazilian E-Commerce Public Dataset by Olist")