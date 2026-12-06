import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

# ==========================================
# 1. KONFIGURASI HALAMAN & TEMA VISUALISASI
# ==========================================
st.set_page_config(
    page_title="Beijing Air Quality Dashboard",
    page_icon="🌫️",
    layout="wide"
)
sns.set_theme(style="whitegrid")


# ==========================================
# 2. FUNGSI MEMUAT DATA (DENGAN CACHE)
# ==========================================
@st.cache_data
def load_data():
    # Menggunakan path relatif terhadap lokasi file dashboard.py agar aman di lokal & Streamlit Cloud
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "main_data.csv")
    df = pd.read_csv(file_path)
    df["date"] = pd.to_datetime(df["date"])
    return df


df = load_data()

# ==========================================
# 3. SIDEBAR FILTER INTERAKTIF
# ==========================================
with st.sidebar:
    st.title("🌫️ Filter Analisis")
    st.markdown("Gunakan filter di bawah untuk mengeksplorasi kualitas udara Beijing (2013–2017).")

    # Filter rentang tanggal
    min_date = df["date"].min().date()
    max_date = df["date"].max().date()

    date_range = st.date_input(
        "Rentang Tanggal",
        value=[min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )

    # Antisipasi jika user baru memilih 1 tanggal pada date_input
    if len(date_range) == 2:
        start_date, end_date = date_range[0], date_range[1]
    else:
        start_date, end_date = date_range[0], date_range[0]

    # Filter pilihan stasiun pemantauan
    all_stations = sorted(df["station"].unique())
    selected_stations = st.multiselect(
        "Pilih Stasiun Pemantauan",
        options=all_stations,
        default=all_stations
    )

    st.divider()
    st.caption("Sumber Data: Beijing Multi-Site Air-Quality Dataset (2013–2017)")

# Validasi jika user mengosongkan pilihan stasiun
if not selected_stations:
    st.warning("⚠️ Silakan pilih minimal 1 stasiun pemantauan pada panel sidebar.")
    st.stop()

# Menerapkan filter tanggal & stasiun ke DataFrame
filtered_df = df[
    (df["date"].dt.date >= start_date) &
    (df["date"].dt.date <= end_date) &
    (df["station"].isin(selected_stations))
]

# ==========================================
# 4. HEADER & RINGKASAN METRIK UTAMA (KPI)
# ==========================================
st.title("📊 Beijing Air Quality Analysis Dashboard (2013–2017)")
st.markdown(
    "Dashboard interaktif untuk menganalisis tren konsentrasi polutan **PM2.5** dan **PM10**, "
    "pengaruh faktor meteorologi (**angin, suhu, dan curah hujan**), serta klasifikasi kategori kualitas udara (**AQI Binning**)."
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Rata-rata PM2.5", f"{filtered_df['PM2.5'].mean():.2f} µg/m³")
col2.metric("Rata-rata PM10", f"{filtered_df['PM10'].mean():.2f} µg/m³")
col3.metric("Rata-rata Suhu (TEMP)", f"{filtered_df['TEMP'].mean():.1f} °C")
col4.metric("Kecepatan Angin (WSPM)", f"{filtered_df['WSPM'].mean():.2f} m/s")

st.divider()

# ==========================================
# 5. VISUALISASI PERTANYAAN 1: STASIUN & TREN MUSIMAN
# ==========================================
st.subheader("1. Perbandingan Polusi Antar Stasiun & Pola Musiman")
tab1, tab2 = st.tabs(["📍 Peringkat Polusi per Stasiun", "📅 Fluktuasi Musiman Bulanan"])

with tab1:
    station_avg = (
        filtered_df.groupby("station")[["PM2.5", "PM10"]]
        .mean()
        .sort_values(by="PM2.5", ascending=False)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(11, 5))
    colors = ["#D9534F" if i < 3 else "#5BC0DE" for i in range(len(station_avg))]
    sns.barplot(
        data=station_avg,
        x="PM2.5",
        y="station",
        palette=colors,
        hue="station",
        legend=False,
        ax=ax
    )
    ax.set_title("Rata-rata Konsentrasi PM2.5 per Stasiun", fontsize=13, fontweight="bold")
    ax.set_xlabel("Rata-rata PM2.5 (µg/m³)")
    ax.set_ylabel("Stasiun Pemantauan")

    for idx, row in station_avg.iterrows():
        ax.text(row["PM2.5"] + 0.5, idx, f"{row['PM2.5']:.2f}", va="center", fontsize=9.5)

    ax.set_xlim(0, max(station_avg["PM2.5"].max() * 1.15, 10))
    st.pyplot(fig)

with tab2:
    monthly_avg = filtered_df.groupby("month")[["PM2.5", "PM10"]].mean().reset_index()

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(monthly_avg["month"], monthly_avg["PM2.5"], marker="o", linewidth=2.5, color="#D9534F", label="PM2.5")
    ax.plot(monthly_avg["month"], monthly_avg["PM10"], marker="s", linewidth=2.5, color="#2B5C8F", label="PM10")
    ax.set_title("Pola Fluktuasi Bulanan Rata-rata PM2.5 dan PM10", fontsize=13, fontweight="bold")
    ax.set_xlabel("Bulan (1 = Januari, 12 = Desember)")
    ax.set_ylabel("Konsentrasi (µg/m³)")
    ax.set_xticks(range(1, 13))
    ax.legend()
    st.pyplot(fig)

st.divider()

# ==========================================
# 6. VISUALISASI PERTANYAAN 2: PENGARUH FAKTOR CUACA
# ==========================================
st.subheader("2. Pengaruh Faktor Meteorologi terhadap Kualitas Udara")
c1, c2 = st.columns(2)

with c1:
    fig, ax = plt.subplots(figsize=(6.5, 5))
    corr_cols = ["PM2.5", "PM10", "WSPM", "TEMP", "RAIN", "DEWP", "PRES"]
    sns.heatmap(filtered_df[corr_cols].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax)
    ax.set_title("Matriks Korelasi Polutan & Cuaca", fontsize=12, fontweight="bold")
    st.pyplot(fig)

with c2:
    temp_df = filtered_df.copy()
    temp_df["Kondisi"] = np.where(temp_df["RAIN"] > 0, "Hari Hujan (RAIN > 0)", "Tanpa Hujan (RAIN = 0)")
    rain_comp = (
        temp_df.groupby("Kondisi")[["PM2.5", "PM10"]]
        .mean()
        .reset_index()
        .melt(id_vars="Kondisi", var_name="Polutan", value_name="Rata_rata")
    )

    fig, ax = plt.subplots(figsize=(6.5, 5))
    sns.barplot(
        data=rain_comp,
        x="Polutan",
        y="Rata_rata",
        hue="Kondisi",
        palette=["#2B5C8F", "#95A5A6"],
        ax=ax
    )
    ax.set_title("Perbandingan Polusi: Hari Hujan vs Tanpa Hujan", fontsize=12, fontweight="bold")
    ax.set_ylabel("Rata-rata Konsentrasi (µg/m³)")
    ax.set_xlabel("")
    ax.legend(title="Kondisi Cuaca")

    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f", padding=3)

    st.pyplot(fig)

st.divider()

# ==========================================
# 7. ANALISIS LANJUTAN: CLUSTERING (AQI BINNING)
# ==========================================
st.subheader("3. Analisis Lanjutan: Distribusi Kategori Kualitas Udara (AQI Binning)")
st.markdown(
    "Pengelompokan tingkat konsentrasi harian **PM2.5** ke dalam 6 kelas standar kualitas udara "
    "(*Good*, *Moderate*, *Unhealthy for Sensitive Groups*, *Unhealthy*, *Very Unhealthy*, dan *Hazardous*)."
)

aqi_labels = ["Good", "Moderate", "Unhealthy (Sensitive)", "Unhealthy", "Very Unhealthy", "Hazardous"]
aqi_pct = pd.crosstab(filtered_df["station"], filtered_df["AQI_Category"], normalize="index") * 100
aqi_pct = aqi_pct.reindex(columns=[l for l in aqi_labels if l in aqi_pct.columns], fill_value=0)

# Urutkan sesuai peringkat stasiun paling tercemar
ordered_stations = [s for s in station_avg["station"] if s in aqi_pct.index]
aqi_pct = aqi_pct.loc[ordered_stations]

aqi_colors = ["#2ECC71", "#F1C40F", "#E67E22", "#E74C3C", "#8E44AD", "#4A235A"]
fig, ax = plt.subplots(figsize=(12, 5.5))
aqi_pct.plot(kind="barh", stacked=True, color=aqi_colors[:len(aqi_pct.columns)], ax=ax)
ax.set_title("Proporsi Kategori AQI Harian per Stasiun (%)", fontsize=13, fontweight="bold")
ax.set_xlabel("Persentase Hari (%)")
ax.set_ylabel("Stasiun Pemantauan")
ax.legend(title="Kategori AQI (PM2.5)", bbox_to_anchor=(1.02, 1), loc="upper left")
ax.invert_yaxis()
st.pyplot(fig)