import streamlit as st
import pandas as pd

st.set_page_config(page_title="Dashboard UAS - Analisis Penjualan", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("data/dataset_bersih.csv")
    df["tanggal"] = pd.to_datetime(df["tanggal"])
    return df

df = load_data()

st.title("📊 Dashboard Analisis Penjualan (Proyek UAS)")
st.caption("Dataset bersih hasil preprocessing • Filter interaktif memperbarui KPI & visualisasi pivot table secara dinamis.")

# Sidebar Filters
st.sidebar.header("Filter Interaktif")
min_date, max_date = df["tanggal"].min().date(), df["tanggal"].max().date()
date_range = st.sidebar.date_input("Rentang Tanggal", value=(min_date, max_date), min_value=min_date, max_value=max_date)

kategori_sel = st.sidebar.multiselect("Kategori", sorted(df["kategori"].unique()), default=sorted(df["kategori"].unique()))
wilayah_sel = st.sidebar.multiselect("Wilayah / Cabang", sorted(df["wilayah"].unique()), default=sorted(df["wilayah"].unique()))
channel_sel = st.sidebar.multiselect("Channel", sorted(df["channel"].unique()), default=sorted(df["channel"].unique()))

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_d, end_d = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start_d, end_d = pd.to_datetime(min_date), pd.to_datetime(max_date)

filtered = df[
    (df["tanggal"] >= start_d) & (df["tanggal"] <= end_d) &
    (df["kategori"].isin(kategori_sel)) &
    (df["wilayah"].isin(wilayah_sel)) &
    (df["channel"].isin(channel_sel))
]

# KPI Row
total_rev = filtered["pendapatan"].sum()
total_orders = filtered["order_id"].nunique()
total_qty = filtered["qty"].sum()
avg_disc = filtered["diskon_pct"].mean() if len(filtered) else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Pendapatan", f"Rp {total_rev:,.0f}")
c2.metric("Jumlah Transaksi", f"{total_orders:,}")
c3.metric("Total Unit Terjual", f"{total_qty:,}")
c4.metric("Rata-Rata Diskon", f"{avg_disc:.1f}%")

st.divider()

# Pivot Visuals
col_a, col_b = st.columns(2)
with col_a:
    st.subheader("1. Tren Pendapatan Bulanan (Pivot)")
    pivot_bulan = filtered.pivot_table(index="bulan", values="pendapatan", aggfunc="sum")
    st.line_chart(pivot_bulan)

with col_b:
    st.subheader("2. Pendapatan per Kategori (Pivot)")
    pivot_kat = filtered.pivot_table(index="kategori", values="pendapatan", aggfunc="sum").sort_values("pendapatan", ascending=False)
    st.bar_chart(pivot_kat)

st.subheader("3. Matriks Wilayah x Channel (Pivot Table)")
pivot_wc = filtered.pivot_table(index="wilayah", columns="channel", values="pendapatan", aggfunc="sum", fill_value=0)
st.dataframe(pivot_wc.style.format("Rp {:,.0f}"), use_container_width=True)

st.subheader("4. Dataset Bersih")
st.dataframe(filtered.head(100), use_container_width=True)
