
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# =====================================================
# 1. KONFIGURASI DASHBOARD
# =====================================================
st.set_page_config(
    page_title="FIFA Player Analytics Dashboard",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ FIFA PLAYER ANALYTICS DASHBOARD")
st.caption("Visualisasi Data Pemain Sepak Bola FIFA 18–FIFA 25 | M1, M2, M3")

# =====================================================
# 2. LOAD DATA
# =====================================================
@st.cache_data
def load_data():
    df = pd.read_csv("03_Dataset_Cleaned.csv.gz")

    # Kolom numerik
    numeric_cols = [
        "overall", "potential", "age_fifa",
        "value_eur", "wage_eur", "fifa_version",
        "pace", "shooting", "passing"
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Bersihkan spasi pada nama kolom
    df.columns = df.columns.str.strip()

    return df


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "File 03_Dataset_Cleaned.csv tidak ditemukan. "
        "Pastikan file berada satu folder dengan app.py."
    )
    st.stop()

# =====================================================
# 3. VALIDASI KOLOM
# =====================================================
required_cols = [
    "fifa_version",
    "short_name",
    "overall",
    "potential",
    "age_fifa",
    "league_name"
]

missing_cols = [c for c in required_cols if c not in df.columns]

if missing_cols:
    st.error(f"Kolom berikut tidak ditemukan: {missing_cols}")
    st.write("Kolom yang tersedia:", df.columns.tolist())
    st.stop()

# Kolom posisi
position_col = "pos" if "pos" in df.columns else "player_positions"

# =====================================================
# 4. SIDEBAR FILTER GLOBAL
# =====================================================
st.sidebar.title("⚙️ Filter Dashboard")
st.sidebar.caption("Filter berlaku pada seluruh analisis yang relevan.")

# Filter FIFA
versions = sorted(df["fifa_version"].dropna().unique().tolist())

selected_versions = st.sidebar.multiselect(
    "Pilih FIFA Series",
    options=versions,
    default=versions,
    format_func=lambda x: f"FIFA {x}"
)

# Filter Liga
leagues = sorted(df["league_name"].dropna().unique().tolist())

selected_leagues = st.sidebar.multiselect(
    "Pilih Liga",
    options=leagues,
    default=leagues
)

# Filter Posisi
if position_col in df.columns:
    positions = sorted(df[position_col].dropna().astype(str).unique().tolist())

    selected_positions = st.sidebar.multiselect(
        "Pilih Posisi",
        options=positions,
        default=positions
    )
else:
    selected_positions = []

# Filter Usia
age_min = int(df["age_fifa"].min())
age_max = int(df["age_fifa"].max())

age_range = st.sidebar.slider(
    "Rentang Usia Pemain",
    min_value=age_min,
    max_value=age_max,
    value=(age_min, age_max)
)

# =====================================================
# 5. TERAPKAN FILTER GLOBAL
# =====================================================
filtered_df = df.copy()

if selected_versions:
    filtered_df = filtered_df[
        filtered_df["fifa_version"].isin(selected_versions)
    ]
else:
    filtered_df = filtered_df.iloc[0:0]

if selected_leagues:
    filtered_df = filtered_df[
        filtered_df["league_name"].isin(selected_leagues)
    ]
else:
    filtered_df = filtered_df.iloc[0:0]

if position_col in filtered_df.columns:
    if selected_positions:
        filtered_df = filtered_df[
            filtered_df[position_col].astype(str).isin(selected_positions)
        ]
    else:
        filtered_df = filtered_df.iloc[0:0]

filtered_df = filtered_df[
    filtered_df["age_fifa"].between(age_range[0], age_range[1])
]

st.sidebar.divider()
st.sidebar.metric("Total Entri Terfilter", f"{len(filtered_df):,}")
st.sidebar.caption(f"Total dataset: {len(df):,} entri")

# =====================================================
# 6. FUNGSI BANTUAN
# =====================================================
def rupiah_euro(value):
    if pd.isna(value):
        return "-"
    return f"€{value:,.0f}"


def show_empty(data):
    if data.empty:
        st.info("Tidak ada data yang sesuai dengan filter saat ini.")
        return True
    return False


def player_columns(data):
    columns = [
        "short_name",
        "age_fifa",
        "overall",
        "potential",
        "club_name",
        "league_name",
        "fifa_version"
    ]
    return [c for c in columns if c in data.columns]


# =====================================================
# 7. NAVIGASI UTAMA
# =====================================================
tabs = st.tabs([
    "Overview",
    "Pemain Muda",
    "Pemain Terbaik",
    "Analisis Liga",
    "Analisis Tambahan",
    "M1 - Eksplorasi",
    "M2 - Data Cleaning",
    "M3 - Visualisasi"
])

# =====================================================
# TAB 1: OVERVIEW
# =====================================================
with tabs[0]:

    st.header("Ringkasan Data FIFA")

    if not show_empty(filtered_df):

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Entri Pemain",
            f"{len(filtered_df):,}"
        )

        c2.metric(
            "Rata-rata Overall",
            f"{filtered_df['overall'].mean():.2f}"
        )

        c3.metric(
            "Rating Tertinggi",
            f"{filtered_df['overall'].max():.0f}"
        )

        c4.metric(
            "Rata-rata Usia",
            f"{filtered_df['age_fifa'].mean():.1f} Tahun"
        )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Rata-rata Rating FIFA")

            rating_version = (
                filtered_df.groupby("fifa_version")["overall"]
                .mean()
                .reset_index()
            )

            fig = px.line(
                rating_version,
                x="fifa_version",
                y="overall",
                markers=True,
                title="Tren Rata-rata Overall FIFA"
            )

            fig.update_layout(
                xaxis_title="FIFA Series",
                yaxis_title="Rata-rata Overall"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("Distribusi Posisi Pemain")

            if position_col in filtered_df.columns:
                pos_count = (
                    filtered_df[position_col]
                    .value_counts()
                    .reset_index()
                )
                pos_count.columns = ["Posisi", "Jumlah"]

                fig = px.pie(
                    pos_count,
                    names="Posisi",
                    values="Jumlah",
                    hole=0.4,
                    title="Komposisi Posisi Pemain"
                )

                st.plotly_chart(fig, use_container_width=True)

        st.subheader("Distribusi Rating Pemain")

        fig = px.histogram(
            filtered_df,
            x="overall",
            nbins=20,
            title="Distribusi Overall Pemain",
            labels={"overall": "Overall Rating"}
        )

        st.plotly_chart(fig, use_container_width=True)


# =====================================================
# TAB 2: 10 PEMAIN MUDA BERPOTENSI
# =====================================================
with tabs[1]:

    st.header("10 Pemain Muda Berpotensi")

    max_age = st.slider(
        "Batas usia maksimal",
        min_value=16,
        max_value=25,
        value=23
    )

    young_df = filtered_df[
        filtered_df["age_fifa"] <= max_age
    ].copy()

    if not show_empty(young_df):

        young_df["growth"] = (
            young_df["potential"] - young_df["overall"]
        )

        young_sorted = young_df.sort_values(
            ["potential", "overall"],
            ascending=False
        )

        top10 = young_sorted.head(10)

        st.subheader("Top 10 Wonderkids")

        st.dataframe(
            top10[player_columns(top10) + ["growth"]],
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            top10.sort_values("potential"),
            x="potential",
            y="short_name",
            orientation="h",
            color="overall",
            text="potential",
            title="10 Pemain Muda dengan Potential Tertinggi",
            labels={
                "potential": "Potential",
                "short_name": "Nama Pemain",
                "overall": "Overall"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Alternatif Visualisasi")

        alt_type = st.selectbox(
            "Pilih visualisasi alternatif",
            [
                "Scatter Overall vs Potential",
                "Perbandingan Overall dan Potential"
            ],
            key="young_alt"
        )

        if alt_type == "Scatter Overall vs Potential":

            fig = px.scatter(
                young_sorted.head(30),
                x="overall",
                y="potential",
                size="potential",
                color="age_fifa",
                hover_name="short_name",
                title="Hubungan Overall dan Potential Pemain Muda"
            )

        else:

            fig = px.bar(
                top10,
                x="short_name",
                y=["overall", "potential"],
                barmode="group",
                title="Perbandingan Overall dan Potential"
            )

        st.plotly_chart(fig, use_container_width=True)

        with st.expander("Lihat Alternatif Pemain Peringkat 11–20"):

            alt = young_sorted.iloc[10:20]

            if alt.empty:
                st.info("Belum tersedia alternatif pemain.")
            else:
                st.dataframe(
                    alt[player_columns(alt) + ["growth"]],
                    use_container_width=True,
                    hide_index=True
                )


# =====================================================
# TAB 3: PEMAIN TERBAIK PER FIFA SERIES
# =====================================================
with tabs[2]:

    st.header("10 Pemain FIFA Terbaik Setiap Series")

    if not show_empty(filtered_df):

        available_series = sorted(
            filtered_df["fifa_version"].dropna().unique()
        )

        chosen_series = st.selectbox(
            "Pilih FIFA Series",
            available_series,
            format_func=lambda x: f"FIFA {x}"
        )

        series_df = filtered_df[
            filtered_df["fifa_version"] == chosen_series
        ].copy()

        series_df = series_df.sort_values(
            ["overall", "potential"],
            ascending=False
        )

        st.subheader(f"Top 10 Pemain FIFA {chosen_series}")

        top10 = series_df.head(10)

        st.dataframe(
            top10[player_columns(top10)],
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            top10.sort_values("overall"),
            x="overall",
            y="short_name",
            orientation="h",
            color="potential",
            text="overall",
            title=f"10 Pemain dengan Overall Tertinggi - FIFA {chosen_series}"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Alternatif Visualisasi")

        alternative = st.selectbox(
            "Pilih bentuk grafik",
            ["Bar Chart", "Scatter Plot"],
            key="best_alt"
        )

        if alternative == "Bar Chart":

            fig = px.bar(
                top10,
                x="short_name",
                y="overall",
                title="Ranking Overall Pemain"
            )

        else:

            fig = px.scatter(
                series_df.head(30),
                x="overall",
                y="potential",
                hover_name="short_name",
                size="overall",
                title="Perbandingan Overall dan Potential"
            )

        st.plotly_chart(fig, use_container_width=True)

        with st.expander("Alternatif Pemain Peringkat 11–20"):

            st.dataframe(
                series_df.iloc[10:20][player_columns(series_df)],
                use_container_width=True,
                hide_index=True
            )


# =====================================================
# TAB 4: ANALISIS LIGA
# =====================================================
with tabs[3]:

    st.header("Liga dengan Rating Tertinggi")

    if not show_empty(filtered_df):

        league_stats = (
            filtered_df.groupby("league_name")
            .agg(
                rata_rata_overall=("overall", "mean"),
                rata_rata_potential=("potential", "mean"),
                jumlah_entri=("overall", "count")
            )
            .reset_index()
        )

        # Minimal 100 entri sesuai ketentuan analisis
        league_stats = league_stats[
            league_stats["jumlah_entri"] >= 100
        ].sort_values(
            "rata_rata_overall",
            ascending=False
        )

        if league_stats.empty:

            st.warning(
                "Tidak ada liga yang memenuhi minimal 100 entri."
            )

        else:

            top_leagues = league_stats.head(10)

            st.subheader("Top 10 Liga Berdasarkan Overall")

            fig = px.bar(
                top_leagues.sort_values("rata_rata_overall"),
                x="rata_rata_overall",
                y="league_name",
                orientation="h",
                text="rata_rata_overall",
                title="10 Liga dengan Rata-rata Overall Tertinggi"
            )

            fig.update_traces(
                texttemplate="%{text:.2f}"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.dataframe(
                top_leagues.round(2),
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Alternatif Visualisasi")

            league_alt = st.selectbox(
                "Pilih grafik alternatif",
                ["Lollipop Style", "Potential vs Overall"],
                key="league_alt"
            )

            if league_alt == "Lollipop Style":

                fig = go.Figure()

                fig.add_trace(
                    go.Scatter(
                        x=top_leagues["rata_rata_overall"],
                        y=top_leagues["league_name"],
                        mode="markers+text",
                        text=top_leagues["rata_rata_overall"].round(2),
                        textposition="middle right",
                        marker=dict(size=12)
                    )
                )

                fig.update_layout(
                    title="Perbandingan Rating Liga"
                )

            else:

                fig = px.scatter(
                    top_leagues,
                    x="rata_rata_overall",
                    y="rata_rata_potential",
                    size="jumlah_entri",
                    hover_name="league_name",
                    title="Overall vs Potential Setiap Liga"
                )

            st.plotly_chart(fig, use_container_width=True)

            with st.expander("Alternatif Liga Peringkat 11–20"):

                st.dataframe(
                    league_stats.iloc[10:20].round(2),
                    use_container_width=True,
                    hide_index=True
                )


# =====================================================
# TAB 5: ANALISIS TAMBAHAN
# =====================================================
with tabs[4]:

    st.header("Analisis Tambahan Pemain")

    if not show_empty(filtered_df):

        option = st.selectbox(
            "Pilih analisis",
            [
                "10 Pemain dengan Nilai Pasar Tertinggi",
                "10 Pemain dengan Gaji Tertinggi",
                "Pemain Terbaik Setiap Posisi",
                "Negara dengan Pemain Terbanyak"
            ]
        )

        if option == "10 Pemain dengan Nilai Pasar Tertinggi":

            if "value_eur" in filtered_df.columns:

                result = filtered_df.nlargest(10, "value_eur")

                st.dataframe(
                    result[player_columns(result) + ["value_eur"]],
                    use_container_width=True,
                    hide_index=True
                )

                fig = px.bar(
                    result.sort_values("value_eur"),
                    x="value_eur",
                    y="short_name",
                    orientation="h",
                    title="10 Pemain dengan Nilai Pasar Tertinggi"
                )

                st.plotly_chart(fig, use_container_width=True)

        elif option == "10 Pemain dengan Gaji Tertinggi":

            if "wage_eur" in filtered_df.columns:

                result = filtered_df.nlargest(10, "wage_eur")

                st.dataframe(
                    result[player_columns(result) + ["wage_eur"]],
                    use_container_width=True,
                    hide_index=True
                )

                fig = px.bar(
                    result.sort_values("wage_eur"),
                    x="wage_eur",
                    y="short_name",
                    orientation="h",
                    title="10 Pemain dengan Gaji Tertinggi"
                )

                st.plotly_chart(fig, use_container_width=True)

        elif option == "Pemain Terbaik Setiap Posisi":

            if position_col in filtered_df.columns:

                result = (
                    filtered_df.sort_values("overall", ascending=False)
                    .groupby(position_col)
                    .head(1)
                )

                st.dataframe(
                    result[player_columns(result)],
                    use_container_width=True,
                    hide_index=True
                )

        elif option == "Negara dengan Pemain Terbanyak":

            if "nationality_name" in filtered_df.columns:

                result = (
                    filtered_df["nationality_name"]
                    .value_counts()
                    .head(10)
                    .reset_index()
                )

                result.columns = ["Negara", "Jumlah Pemain"]

                fig = px.bar(
                    result,
                    x="Negara",
                    y="Jumlah Pemain",
                    title="10 Negara dengan Entri Pemain Terbanyak"
                )

                st.plotly_chart(fig, use_container_width=True)


# =====================================================
# TAB 6: M1 - EKSPLORASI DATA
# =====================================================
with tabs[5]:

    st.header("M1 - Identifikasi dan Eksplorasi Data")

    st.markdown("""
    M1 menggunakan pendekatan **What – Why – How** untuk memahami
    karakteristik dataset, menentukan pertanyaan analisis, dan
    memilih visualisasi yang sesuai.
    """)

    c1, c2, c3 = st.columns(3)

    c1.metric("Baris Dataset Awal", "28.436")
    c2.metric("Kolom Dataset Awal", "135")
    c3.metric("FIFA Series", "8")

    st.subheader("Identifikasi Atribut")

    attribute_info = pd.DataFrame({
        "Atribut": [
            "fifa_version",
            "short_name",
            "player_positions",
            "overall",
            "potential",
            "value_eur",
            "wage_eur",
            "age_fifa",
            "pos",
            "league_name",
            "nationality_name",
            "pace, shooting, passing"
        ],
        "Tipe Data": [
            "Ordinal",
            "Kategorikal Nominal",
            "Kategorikal Nominal",
            "Kuantitatif Diskrit",
            "Kuantitatif Diskrit",
            "Kuantitatif Kontinu",
            "Kuantitatif Kontinu",
            "Kuantitatif Diskrit",
            "Kategorikal Nominal",
            "Kategorikal Nominal",
            "Kategorikal Nominal",
            "Kuantitatif Diskrit"
        ],
        "Keterangan": [
            "Urutan FIFA 18–25",
            "Nama pemain",
            "Posisi bermain",
            "Rating keseluruhan",
            "Potensi rating maksimal",
            "Nilai pasar Euro",
            "Gaji mingguan Euro",
            "Usia pemain",
            "Kelompok posisi",
            "Nama liga",
            "Negara asal",
            "Atribut kemampuan"
        ]
    })

    st.dataframe(
        attribute_info,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Lima Pertanyaan Analisis M1")

    questions = pd.DataFrame({
        "Kode": ["Q1", "Q2", "Q3", "Q4", "Q5"],
        "Pertanyaan": [
            "Bagaimana tren rata-rata rating FIFA 18–25?",
            "Bagaimana sebaran rating berdasarkan posisi?",
            "Apakah nilai pasar tinggi berkaitan dengan gaji tinggi?",
            "Bagaimana distribusi usia pemain?",
            "Liga mana yang memiliki rata-rata rating tertinggi?"
        ],
        "Visualisasi": [
            "Line Chart",
            "Boxplot",
            "Scatter Plot",
            "Histogram",
            "Horizontal Bar Chart"
        ]
    })

    st.dataframe(
        questions,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Statistik Deskriptif")

    st.dataframe(
        filtered_df[
            ["overall", "potential", "age_fifa", "value_eur", "wage_eur"]
        ].describe().round(2),
        use_container_width=True
    )


# =====================================================
# TAB 7: M2 - DATA CLEANING
# =====================================================
with tabs[6]:

    st.header("M2 - Data Cleaning dan Preparation")

    st.markdown("""
    Bagian ini menampilkan kondisi kualitas dataset yang digunakan
    dashboard setelah proses cleaning.
    """)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Jumlah Baris", f"{len(df):,}")
    c2.metric("Jumlah Kolom", f"{len(df.columns):,}")
    c3.metric(
        "Data Duplikat",
        f"{df.duplicated().sum():,}"
    )
    c4.metric(
        "Total Missing Values",
        f"{df.isna().sum().sum():,}"
    )

    st.subheader("Pemeriksaan Missing Values")

    missing_data = (
        df.isna().sum()
        .reset_index()
    )

    missing_data.columns = ["Atribut", "Jumlah Kosong"]

    missing_data = missing_data[
        missing_data["Jumlah Kosong"] > 0
    ].sort_values(
        "Jumlah Kosong",
        ascending=False
    )

    if missing_data.empty:
        st.success("Tidak terdapat missing values pada dataset.")
    else:

        st.dataframe(
            missing_data,
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            missing_data.head(15),
            x="Jumlah Kosong",
            y="Atribut",
            orientation="h",
            title="15 Atribut dengan Missing Values Terbanyak"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Pemeriksaan Infinity")

    numeric_data = df.select_dtypes(include=np.number)

    infinity_count = np.isinf(
        numeric_data.to_numpy()
    ).sum()

    st.metric("Total Nilai Infinity", f"{infinity_count:,}")

    st.subheader("Kondisi Atribut Utama")

    main_cols = [
        c for c in [
            "fifa_version",
            "overall",
            "potential",
            "value_eur",
            "wage_eur",
            "age_fifa",
            "pos",
            "league_name"
        ]
        if c in df.columns
    ]

    quality = pd.DataFrame({
        "Atribut": main_cols,
        "Missing Values": [
            df[c].isna().sum() for c in main_cols
        ],
        "Jumlah Data Terisi": [
            df[c].notna().sum() for c in main_cols
        ]
    })

    st.dataframe(
        quality,
        use_container_width=True,
        hide_index=True
    )



# =====================================================
# TAB 8: M3 - LIMA VISUALISASI UTAMA
# =====================================================
with tabs[7]:

    st.header("M3 - Implementasi Visualisasi Dasar")

    st.caption(
        "Lima grafik utama berdasarkan pertanyaan analisis M1."
    )

    if not show_empty(filtered_df):

        # ---------------------------------------------
        # G1: TREN RATING
        # ---------------------------------------------
        st.subheader("G1 - Tren Rata-rata Rating FIFA")

        g1 = (
            filtered_df.groupby("fifa_version")
            .agg(
                rata_rata=("overall", "mean"),
                jumlah_entri=("overall", "count")
            )
            .reset_index()
        )

        fig = px.line(
            g1,
            x="fifa_version",
            y="rata_rata",
            markers=True,
            title="Tren Rata-rata Overall FIFA 18–25"
        )

        fig.update_yaxes(
            title="Rata-rata Overall",
            range=[70, max(75, g1["rata_rata"].max() + 1)]
        )

        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(g1.round(2), use_container_width=True, hide_index=True)

        st.divider()

        # ---------------------------------------------
        # G2: BOXPLOT POSISI
        # ---------------------------------------------
        st.subheader("G2 - Sebaran Rating Berdasarkan Posisi")

        if position_col in filtered_df.columns:

            fig = px.box(
                filtered_df,
                x=position_col,
                y="overall",
                points="outliers",
                title="Distribusi Overall Berdasarkan Posisi"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # ---------------------------------------------
        # G3: NILAI PASAR VS GAJI
        # ---------------------------------------------
        st.subheader("G3 - Hubungan Nilai Pasar dan Gaji")

        if "value_eur" in filtered_df.columns and "wage_eur" in filtered_df.columns:

            g3 = filtered_df[
                (filtered_df["value_eur"] > 0) &
                (filtered_df["wage_eur"] > 0)
            ].copy()

            if len(g3) > 1:

                spearman = g3[
                    ["value_eur", "wage_eur"]
                ].corr(method="spearman").iloc[0, 1]

                st.metric(
                    "Korelasi Spearman",
                    f"{spearman:.3f}"
                )

                fig = px.scatter(
                    g3,
                    x="value_eur",
                    y="wage_eur",
                    opacity=0.25,
                    log_x=True,
                    log_y=True,
                    title="Nilai Pasar vs Gaji (Skala Logaritmik)",
                    labels={
                        "value_eur": "Nilai Pasar (€)",
                        "wage_eur": "Gaji Mingguan (€)"
                    }
                )

                st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # ---------------------------------------------
        # G4: DISTRIBUSI USIA
        # ---------------------------------------------
        st.subheader("G4 - Distribusi Usia Pemain")

        g4 = (
            filtered_df["age_fifa"]
            .dropna()
            .value_counts()
            .sort_index()
            .reset_index()
        )

        g4.columns = ["Usia", "Jumlah Entri"]

        fig = px.bar(
            g4,
            x="Usia",
            y="Jumlah Entri",
            title="Distribusi Usia Pemain FIFA",
            text="Jumlah Entri"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # ---------------------------------------------
        # G5: RATING ANTARLIGA
        # ---------------------------------------------
        st.subheader("G5 - Rata-rata Rating Antar Liga")

        g5 = (
            filtered_df.groupby("league_name")
            .agg(
                rata_rata=("overall", "mean"),
                jumlah_entri=("overall", "count")
            )
            .reset_index()
        )

        g5 = g5[
            g5["jumlah_entri"] >= 100
        ].sort_values(
            "rata_rata",
            ascending=False
        )

        fig = px.bar(
            g5.head(10).sort_values("rata_rata"),
            x="rata_rata",
            y="league_name",
            orientation="h",
            text="rata_rata",
            title="10 Liga dengan Rata-rata Rating Tertinggi"
        )

        fig.update_traces(texttemplate="%{text:.2f}")

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            g5.head(10).round(2),
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# 9. FOOTER
# =====================================================
st.divider()

st.caption(
    "FIFA Player Analytics Dashboard | "
    "Visualisasi Data | FIFA 18–FIFA 25"
)
