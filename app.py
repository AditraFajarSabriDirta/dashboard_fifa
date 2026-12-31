
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================================================
# 1. KONFIGURASI DASHBOARD
# =====================================================

st.set_page_config(
    page_title="Dashboard FIFA 18-25",
    page_icon="⚽",
    layout="wide"
)

# =====================================================
# 2. MEMBACA DATASET
# =====================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "03_Dataset_Cleaned.csv.gz"


@st.cache_data
def load_data():
    if not DATA_PATH.exists():
        st.error(
            f"Dataset tidak ditemukan di: {DATA_PATH}"
        )
        st.stop()

    df = pd.read_csv(DATA_PATH)

    # Menghapus spasi pada nama kolom
    df.columns = df.columns.str.strip()

    return df


df = load_data()


# =====================================================
# 3. FUNGSI PENCARIAN KOLOM
# =====================================================

def find_column(possible_names):
    """
    Mencari nama kolom berdasarkan beberapa kemungkinan nama.
    """

    for name in possible_names:
        for column in df.columns:
            if column.lower().strip() == name.lower():
                return column

    return None


version_col = find_column([
    "fifa_version",
    "version",
    "fifa"
])

name_col = find_column([
    "short_name",
    "long_name",
    "player_name",
    "name"
])

overall_col = find_column([
    "overall",
    "overall_rating"
])

potential_col = find_column([
    "potential"
])

age_col = find_column([
    "age",
    "age_fifa"
])
position_col = find_column([
    "player_positions",
    "position",
    "positions"
])

nationality_col = find_column([
    "nationality_name",
    "nationality",
    "country"
])

club_col = find_column([
    "club_name",
    "club",
    "team"
])

# Mengubah kolom numerik agar dapat dianalisis
for column in [overall_col, potential_col, age_col]:
    if column is not None:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )


# =====================================================
# 4. HEADER DASHBOARD
# =====================================================

st.title("⚽ Dashboard Visualisasi Data FIFA 18–25")

st.write(
    "Dashboard analisis data pemain sepak bola "
    "berdasarkan FIFA 18 sampai FIFA 25. "
    "Dashboard ini digunakan untuk melihat "
    "perkembangan karakteristik dan performa pemain "
    "dari berbagai versi FIFA."
)

st.divider()


# =====================================================
# 5. INFORMASI DATASET
# =====================================================

st.header("📊 Informasi Dataset")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Data Pemain",
        f"{len(df):,}"
    )

with col2:
    st.metric(
        "Total Kolom",
        f"{len(df.columns):,}"
    )

with col3:
    if version_col:
        total_version = df[version_col].nunique()
        st.metric(
            "Jumlah Versi FIFA",
            total_version
        )
    else:
        st.metric(
            "Jumlah Versi FIFA",
            "Tidak tersedia"
        )

st.divider()


# =====================================================
# 6. FILTER DATA
# =====================================================

st.sidebar.header("🔎 Filter Dashboard")

filtered_df = df.copy()

# Filter versi FIFA
if version_col:
    versions = sorted(
        filtered_df[version_col].dropna().unique().tolist(),
        key=lambda x: str(x)
    )

    selected_versions = st.sidebar.multiselect(
        "Pilih Versi FIFA",
        options=versions,
        default=versions
    )

    filtered_df = filtered_df[
        filtered_df[version_col].isin(selected_versions)
    ]

# Filter negara
if nationality_col:
    countries = sorted(
        filtered_df[nationality_col]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    selected_countries = st.sidebar.multiselect(
        "Pilih Negara",
        options=countries,
        default=[]
    )

    if selected_countries:
        filtered_df = filtered_df[
            filtered_df[nationality_col]
            .astype(str)
            .isin(selected_countries)
        ]

# Filter posisi
if position_col:
    positions = sorted(
        filtered_df[position_col]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    selected_positions = st.sidebar.multiselect(
        "Pilih Posisi",
        options=positions,
        default=[]
    )

    if selected_positions:
        filtered_df = filtered_df[
            filtered_df[position_col]
            .astype(str)
            .isin(selected_positions)
        ]

st.sidebar.divider()

st.sidebar.write(
    f"Jumlah data setelah filter: **{len(filtered_df):,}**"
)


# =====================================================
# 7. RINGKASAN DATA SETELAH FILTER
# =====================================================

st.header("📈 Ringkasan Data Pemain")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Jumlah Pemain",
        f"{len(filtered_df):,}"
    )

with col2:
    if overall_col and not filtered_df[overall_col].dropna().empty:
        average_overall = filtered_df[overall_col].mean()

        st.metric(
            "Rata-rata Overall",
            f"{average_overall:.2f}"
        )
    else:
        st.metric("Rata-rata Overall", "-")

with col3:
    if age_col and not filtered_df[age_col].dropna().empty:
        average_age = filtered_df[age_col].mean()

        st.metric(
            "Rata-rata Usia",
            f"{average_age:.1f} tahun"
        )
    else:
        st.metric("Rata-rata Usia", "-")

st.divider()


# =====================================================
# 8. VISUALISASI DISTRIBUSI OVERALL
# =====================================================

st.header("1. Distribusi Overall Rating Pemain")

if overall_col:

    chart_data = filtered_df.dropna(
        subset=[overall_col]
    )

    if not chart_data.empty:

        fig1 = px.histogram(
            chart_data,
            x=overall_col,
            nbins=20,
            title="Distribusi Overall Rating Pemain",
            labels={
                overall_col: "Overall Rating",
                "count": "Jumlah Pemain"
            }
        )

        fig1.update_layout(
            xaxis_title="Overall Rating",
            yaxis_title="Jumlah Pemain",
            bargap=0.1
        )

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

        st.write(
            "Visualisasi ini menunjukkan persebaran "
            "nilai Overall pemain. Melalui grafik ini, "
            "dapat diketahui rentang rating yang paling "
            "banyak dimiliki oleh pemain."
        )

    else:
        st.warning("Data Overall tidak tersedia.")

else:
    st.warning("Kolom Overall tidak ditemukan.")

st.divider()


# =====================================================
# 9. PERBANDINGAN RATA-RATA OVERALL FIFA
# =====================================================

st.header("2. Perbandingan Overall Antarversi FIFA")

if version_col and overall_col:

    version_data = filtered_df.dropna(
        subset=[version_col, overall_col]
    )

    if not version_data.empty:

        avg_version = (
            version_data
            .groupby(version_col)[overall_col]
            .mean()
            .reset_index()
        )

        avg_version[version_col] = (
            avg_version[version_col].astype(str)
        )

        fig2 = px.bar(
            avg_version,
            x=version_col,
            y=overall_col,
            text_auto=".2f",
            title="Rata-rata Overall Pemain FIFA 18–25",
            labels={
                version_col: "Versi FIFA",
                overall_col: "Rata-rata Overall"
            }
        )

        fig2.update_layout(
            xaxis_title="Versi FIFA",
            yaxis_title="Rata-rata Overall",
            xaxis={"categoryorder": "category ascending"}
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        st.write(
            "Grafik ini membandingkan rata-rata Overall "
            "pemain pada setiap versi FIFA untuk melihat "
            "perubahan rating pemain dari waktu ke waktu."
        )

    else:
        st.warning("Data perbandingan tidak tersedia.")

else:
    st.warning(
        "Kolom versi FIFA atau Overall tidak ditemukan."
    )

st.divider()


# =====================================================
# 10. TOP 10 PEMAIN
# =====================================================

st.header("3. Top 10 Pemain dengan Overall Tertinggi")

if name_col and overall_col:

    top_players = (
        filtered_df
        .dropna(subset=[name_col, overall_col])
        .sort_values(
            by=overall_col,
            ascending=False
        )
        .head(10)
    )

    if not top_players.empty:

        display_columns = [name_col, overall_col]

        if club_col:
            display_columns.append(club_col)

        if nationality_col:
            display_columns.append(nationality_col)

        if age_col:
            display_columns.append(age_col)

        top_table = top_players[display_columns].copy()

        top_table.index = range(1, len(top_table) + 1)

        st.dataframe(
            top_table,
            use_container_width=True
        )

        fig3 = px.bar(
            top_players.sort_values(overall_col),
            x=overall_col,
            y=name_col,
            orientation="h",
            title="10 Pemain dengan Overall Tertinggi",
            labels={
                overall_col: "Overall Rating",
                name_col: "Nama Pemain"
            }
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

    else:
        st.warning("Data pemain tidak tersedia.")

else:
    st.warning("Kolom nama pemain atau Overall tidak ditemukan.")

st.divider()


# =====================================================
# 11. ANALISIS USIA PEMAIN
# =====================================================

st.header("4. Distribusi Usia Pemain")

if age_col:

    age_data = filtered_df.dropna(
        subset=[age_col]
    )

    if not age_data.empty:

        fig4 = px.histogram(
            age_data,
            x=age_col,
            nbins=20,
            title="Distribusi Usia Pemain FIFA",
            labels={
                age_col: "Usia",
                "count": "Jumlah Pemain"
            }
        )

        fig4.update_layout(
            xaxis_title="Usia Pemain",
            yaxis_title="Jumlah Pemain"
        )

        st.plotly_chart(
            fig4,
            use_container_width=True
        )

        st.write(
            "Grafik ini memperlihatkan persebaran usia "
            "pemain sehingga dapat diketahui kelompok usia "
            "yang paling banyak terdapat dalam dataset."
        )

    else:
        st.warning("Data usia tidak tersedia.")

else:
    st.warning("Kolom usia tidak ditemukan.")

st.divider()


# =====================================================
# 12. ANALISIS POSISI PEMAIN
# =====================================================

st.header("5. Distribusi Posisi Pemain")

if position_col:

    position_data = filtered_df.dropna(
        subset=[position_col]
    ).copy()

    if not position_data.empty:

        # Mengambil posisi pertama jika terdapat beberapa posisi
        position_data["Posisi_Utama"] = (
            position_data[position_col]
            .astype(str)
            .str.split(",")
            .str[0]
            .str.strip()
        )

        position_count = (
            position_data["Posisi_Utama"]
            .value_counts()
            .reset_index()
        )

        position_count.columns = [
            "Posisi",
            "Jumlah Pemain"
        ]

        fig5 = px.pie(
            position_count,
            names="Posisi",
            values="Jumlah Pemain",
            title="Persentase Pemain Berdasarkan Posisi",
            hole=0.35
        )

        st.plotly_chart(
            fig5,
            use_container_width=True
        )

        st.write(
            "Diagram ini menunjukkan proporsi pemain "
            "berdasarkan posisi utama dalam permainan sepak bola."
        )

    else:
        st.warning("Data posisi tidak tersedia.")

else:
    st.warning("Kolom posisi tidak ditemukan.")

st.divider()


# =====================================================
# 13. PERBANDINGAN OVERALL DAN POTENTIAL
# =====================================================

st.header("6. Hubungan Overall dan Potential Pemain")

if overall_col and potential_col:

    relationship_data = filtered_df.dropna(
        subset=[overall_col, potential_col]
    )

    if not relationship_data.empty:

        fig6 = px.scatter(
            relationship_data,
            x=overall_col,
            y=potential_col,
            title="Hubungan Overall dan Potential Pemain",
            labels={
                overall_col: "Overall Rating",
                potential_col: "Potential Rating"
            },
            opacity=0.5
        )

        fig6.update_layout(
            xaxis_title="Overall Rating",
            yaxis_title="Potential Rating"
        )

        st.plotly_chart(
            fig6,
            use_container_width=True
        )

        st.write(
            "Scatter plot ini digunakan untuk melihat "
            "hubungan antara kemampuan pemain saat ini "
            "(Overall) dengan potensi kemampuan yang "
            "dapat dicapai (Potential)."
        )

    else:
        st.warning("Data Overall dan Potential tidak tersedia.")

else:
    st.info(
        "Visualisasi hubungan Overall dan Potential "
        "tidak dapat ditampilkan karena kolom tidak ditemukan."
    )

st.divider()


# =====================================================
# 14. TABEL DATASET
# =====================================================

st.header("7. Data Pemain FIFA")

st.write(
    "Berikut merupakan data pemain berdasarkan filter "
    "yang telah dipilih."
)

st.dataframe(
    filtered_df,
    use_container_width=True,
    height=400
)

# Tombol download dataset hasil filter
csv = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Data Hasil Filter",
    data=csv,
    file_name="dataset_fifa_filtered.csv",
    mime="text/csv"
)


# =====================================================
# 15. FOOTER
# =====================================================

st.divider()

st.caption(
    "Dashboard Visualisasi Data Pemain Sepak Bola FIFA 18–25"
)

st.caption(
    "Dikembangkan menggunakan Python, Streamlit, Pandas, dan Plotly."
)
