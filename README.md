# Beijing Air Quality Analysis Dashboard

Proyek analisis data kualitas udara Beijing (2013–2017) mencakup proses Data Wrangling, Exploratory Data Analysis (EDA), Clustering (AQI Binning), serta visualisasi dashboard interaktif menggunakan Streamlit.

## Struktur Direktori

- `dashboard/` : Berisi kode utama aplikasi Streamlit (`dashboard.py`) dan dataset bersih harian (`main_data.csv`).
- `data/` : Berisi 12 file dataset mentah dari masing-masing stasiun pemantauan di Beijing (`PRSA_Data_*.csv`).
- `B26B16007_Proyek_Analisis_Data.ipynb` : Jupyter Notebook berisi seluruh tahapan analisis data.
- `requirements.txt` : Daftar library Python yang dibutuhkan.
- `url.txt` : Tautan publik dashboard yang telah di-deploy ke Streamlit Community Cloud.

## Cara Menjalankan Dashboard di Lokal

1. Clone repository ini:
    ```bash
    git clone https://github.com/hannahm-04 Dasboard-beijing-air-quality.git
    cd Dasboard-beijing-air-quality
    ```
