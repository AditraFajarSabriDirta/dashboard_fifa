# Dashboard Data Pemain FIFA 18–25 (Streamlit)

Visualisasi Data (261851731) Kelas B. Sumber data: FIFA & IRL Soccer Player Data (hasil cleaning M2: 03_Dataset_Cleaned.csv, 7 kolom analisis + nama pemain).

## Menjalankan di komputer
```
pip install -r requirements.txt
streamlit run app.py
```

## Tautan publik (Streamlit Community Cloud)
1. Unggah folder ini ke repositori GitHub (app.py, data_dashboard.csv, requirements.txt).
2. Buka share.streamlit.io, login dengan GitHub, pilih repositori, isi Main file path = `app.py`, lalu Deploy.
3. Salin tautan hasilnya ke laporan M4.

## Isi
Angka ringkas, G1 tren rating, G2 boxplot posisi, G3 nilai vs gaji (skala log, Spearman), G4 usia, G5 rating antarliga. Filter versi, liga, posisi, dan minimal entri berlaku ke semua grafik.
