
import os
import io
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

# ---------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------

st.set_page_config(
    page_title="Multan Road Accident Intelligence",
    page_icon="🚦",
    layout="wide"
)

# ---------------------------------------
# CUSTOM DESIGN
# ---------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #f5f7fb;
}
h1, h2, h3 {
    color: #12304a;
}
.metric-card {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5eaf0;
}
</style>
""", unsafe_allow_html=True)

st.title("🚦 Multan Road Accident Intelligence System")
st.caption(
    "Statistical Analysis | GPS Hotspot Mapping | AI Decision Support"
)

# ---------------------------------------
# SESSION STATE
# ---------------------------------------

if "datasets" not in st.session_state:
    st.session_state.datasets = {}

# ---------------------------------------
# SIDEBAR
# ---------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Upload Data",
        "Stage 3 - Statistical Analysis",
        "Stage 4 - GPS Hotspot Analysis",
        "AI Agent",
        "About Project"
    ]
)

st.sidebar.info(
    "FYP: Statistical Analysis and Risk Prediction "
    "of Road Accidents in Multan"
)

# ---------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------

def read_uploaded_file(file):
    try:
        if file.name.lower().endswith(".csv"):
            return pd.read_csv(file)

        if file.name.lower().endswith((".xlsx", ".xls")):
            return pd.read_excel(file)

    except Exception as error:
        st.error(f"Could not read {file.name}: {error}")

    return None


def find_column(df, keywords):
    columns = {str(col).lower().strip(): col for col in df.columns}

    for keyword in keywords:
        for normalized, original in columns.items():
            if keyword in normalized:
                return original

    return None


def numeric_column(df, keywords):
    col = find_column(df, keywords)

    if col is None:
        return None

    return pd.to_numeric(df[col], errors="coerce")


def dataset_summary(df):
    return {
        "records": len(df),
        "columns": len(df.columns),
        "missing_values": int(df.isna().sum().sum()),
        "column_names": list(map(str, df.columns))
    }


def show_download(df, filename):
    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download CSV",
        data=csv,
        file_name=filename,
        mime="text/csv"
    )


# ---------------------------------------
# UPLOAD DATA
# ---------------------------------------

if page == "Upload Data":

    st.header("📁 Upload Accident Data")

    st.write(
        "Upload your 2023, 2024, 2025 accident records, "
        "Stage 3 workbook, GPS dataset or candidate locations."
    )

    uploaded_files = st.file_uploader(
        "Choose CSV or Excel files",
        type=["csv", "xlsx", "xls"],
        accept_multiple_files=True
    )

    if uploaded_files:
        for file in uploaded_files:

            if file.name not in st.session_state.datasets:
                df = read_uploaded_file(file)

                if df is not None:
                    st.session_state.datasets[file.name] = df

                    st.success(
                        f"{file.name} uploaded successfully."
                    )

        st.subheader("Uploaded Files")

        for name, df in st.session_state.datasets.items():

            with st.expander(name):
                st.write(dataset_summary(df))
                st.dataframe(df.head(10), use_container_width=True)

    if st.session_state.datasets:
        if st.button("Clear Uploaded Data"):
            st.session_state.datasets = {}
            st.rerun()


# ---------------------------------------
# DASHBOARD
# ---------------------------------------

elif page == "Dashboard":

    st.header("📊 Project Dashboard")

    if not st.session_state.datasets:

        st.warning("Please upload your accident datasets first.")

    else:

        total_records = sum(
            len(df) for df in st.session_state.datasets.values()
        )

        total_files = len(st.session_state.datasets)

        total_columns = sum(
            len(df.columns) for df in st.session_state.datasets.values()
        )

        c1, c2, c3 = st.columns(3)

        c1.metric("Uploaded Files", total_files)
        c2.metric("Total Records", f"{total_records:,}")
        c3.metric("Total Columns", total_columns)

        st.subheader("Available Datasets")

        for name, df in st.session_state.datasets.items():

            st.write(f"**{name}** — {len(df):,} records")

        st.info(
            "Use the navigation menu to explore statistical "
            "analysis, GPS mapping and the AI Agent."
        )


# ---------------------------------------
# STAGE 3 - STATISTICAL ANALYSIS
# ---------------------------------------

elif page == "Stage 3 - Statistical Analysis":

    st.header("📈 Stage 3: Statistical Analysis")

    if not st.session_state.datasets:

        st.warning("Upload your accident data first.")

    else:

        selected_file = st.selectbox(
            "Select accident dataset",
            list(st.session_state.datasets.keys())
        )

        df = st.session_state.datasets[selected_file].copy()

        st.subheader("Dataset Overview")

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Records", f"{len(df):,}")
        c2.metric("Total Variables", len(df.columns))
        c3.metric(
            "Missing Values",
            int(df.isna().sum().sum())
        )

        st.subheader("Data Preview")
        st.dataframe(df.head(20), use_container_width=True)

        st.subheader("Data Quality")

        quality = pd.DataFrame({
            "Column": df.columns.astype(str),
            "Missing Values": df.isna().sum().values,
            "Missing Percentage": (
                df.isna().mean().values * 100
            ).round(2)
        })

        st.dataframe(quality, use_container_width=True)

        st.subheader("Numerical Descriptive Statistics")

        numeric_df = df.select_dtypes(include=np.number)

        if not numeric_df.empty:
            st.dataframe(
                numeric_df.describe().round(2),
                use_container_width=True
            )
        else:
            st.info("No numerical columns detected.")

        st.subheader("Accident Trends")

        date_col = find_column(
            df,
            ["date", "accident_date", "incident_date"]
        )

        if date_col:

            dates = pd.to_datetime(
                df[date_col],
                errors="coerce",
                dayfirst=True
            )

            valid_dates = dates.dropna()

            if not valid_dates.empty:

                monthly = (
                    valid_dates.dt.to_period("M")
                    .value_counts()
                    .sort_index()
                )

                monthly_df = pd.DataFrame({
                    "Month": monthly.index.astype(str),
                    "Accidents": monthly.values
                })

                fig = px.line(
                    monthly_df,
                    x="Month",
                    y="Accidents",
                    markers=True,
                    title="Monthly Accident Trend"
                )

                st.plotly_chart(fig, use_container_width=True)

                weekday = (
                    valid_dates.dt.day_name()
                    .value_counts()
                )

                weekday_df = pd.DataFrame({
                    "Weekday": weekday.index,
                    "Accidents": weekday.values
                })

                fig2 = px.bar(
                    weekday_df,
                    x="Weekday",
                    y="Accidents",
                    title="Accidents by Weekday"
                )

                st.plotly_chart(fig2, use_container_width=True)

            else:
                st.warning("Date column found, but no valid dates.")

        else:
            st.info(
                "No date column detected. Monthly trends cannot "
                "be calculated until the date column is mapped."
            )

        st.subheader("Accident Causes")

        cause_col = find_column(
            df,
            ["cause", "reason", "accident_type"]
        )

        if cause_col:

            causes = (
                df[cause_col]
                .fillna("Unknown")
                .astype(str)
                .value_counts()
                .head(15)
                .reset_index()
            )

            causes.columns = ["Cause", "Records"]

            fig3 = px.bar(
                causes,
                x="Records",
                y="Cause",
                orientation="h",
                title="Most Frequently Recorded Causes"
            )

            st.plotly_chart(fig3, use_container_width=True)

        else:
            st.info("No accident cause column detected.")

        show_download(quality, "data_quality_report.csv")


# ---------------------------------------
# STAGE 4 - GPS HOTSPOT ANALYSIS
# ---------------------------------------

elif page == "Stage 4 - GPS Hotspot Analysis":

    st.header("📍 Stage 4: GPS Hotspot Analysis")

    if not st.session_state.datasets:

        st.warning("Upload your GPS dataset first.")

    else:

        selected_file = st.selectbox(
            "Select GPS dataset",
            list(st.session_state.datasets.keys())
        )

        df = st.session_state.datasets[selected_file].copy()

        latitude_col = find_column(
            df, ["latitude", "lat"]
        )

        longitude_col = find_column(
            df, ["longitude", "long", "lon", "lng"]
        )

        if latitude_col and longitude_col:

            df["latitude_numeric"] = pd.to_numeric(
                df[latitude_col], errors="coerce"
            )

            df["longitude_numeric"] = pd.to_numeric(
                df[longitude_col], errors="coerce"
            )

            gps = df.dropna(
                subset=["latitude_numeric", "longitude_numeric"]
            ).copy()

            gps = gps[
                gps["latitude_numeric"].between(-90, 90)
                & gps["longitude_numeric"].between(-180, 180)
            ]

            st.metric(
                "Records with Valid Coordinates",
                f"{len(gps):,}"
            )

            if not gps.empty:

                st.subheader("Accident Location Map")

                st.map(
                    gps.rename(columns={
                        "latitude_numeric": "latitude",
                        "longitude_numeric": "longitude"
                    }),
                    latitude="latitude",
                    longitude="longitude",
                    size=15
                )

                st.subheader("Location Data")
                st.dataframe(gps.head(100), use_container_width=True)

                show_download(
                    gps,
                    "validated_gps_accident_records.csv"
                )

            else:
                st.warning("No valid GPS coordinates found.")

        else:
            st.error(
                "Latitude and longitude columns were not detected. "
                "Check the uploaded file's column names."
            )

    st.warning(
        "Important: Accident concentration is not the same as "
        "actual accident risk. Traffic volume and road exposure "
        "data are required for risk-rate calculations."
    )


# ---------------------------------------
# AI AGENT
# ---------------------------------------

elif page == "AI Agent":

    st.header("🤖 Road Accident Intelligence Agent")

    st.write(
        "Ask questions about your uploaded accident datasets."
    )

    if not st.session_state.datasets:

        st.warning("Upload datasets before asking questions.")

    else:

        question = st.text_area(
            "Enter your question",
            placeholder=(
                "Example: Which year has the highest number "
                "of recorded accidents?"
            )
        )

        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            help="Use your own Gemini API key. Do not publish it."
        )

        if st.button("Analyze with AI"):

            if not question.strip():

                st.warning("Please enter a question.")

            elif not api_key:

                st.warning("Enter a Gemini API key to use the AI Agent.")

            else:

                try:

                    from google import genai

                    client = genai.Client(api_key=api_key)

                    summaries = {}

                    for name, df in st.session_state.datasets.items():

                        summaries[name] = {
                            "shape": list(df.shape),
                            "columns": list(map(str, df.columns)),
                            "sample": df.head(5).to_dict(
                                orient="records"
                            ),
                            "numeric_summary": (
                                df.select_dtypes(include=np.number)
                                .describe()
                                .to_dict()
                            )
                        }

                    prompt = f"""
You are a road accident data analysis assistant
for Traffic Police Multan.

Answer only using the supplied dataset summaries.

User question:
{question}

Dataset information:
{summaries}

Rules:
1. Never invent statistics or records.
2. Clearly state when information is unavailable.
3. Distinguish accident concentration from actual risk.
4. Explain results in simple language.
5. Mention limitations of the available data.
"""

                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt
                    )

                    st.subheader("AI Agent Response")
                    st.write(response.text)

                except Exception as error:

                    st.error(f"AI Agent error: {error}")


# ---------------------------------------
# ABOUT PROJECT
# ---------------------------------------

elif page == "About Project":

    st.header("ℹ️ About the FYP")

    st.markdown("""
    ### Project Title

    Statistical Analysis and Risk Prediction of Road Accidents:
    A Data-Driven Decision Support System for Traffic Police Multan.

    ### Research Stages

    **Stage 1:** Data collection and preparation.

    **Stage 2:** Data cleaning and preprocessing.

    **Stage 3:** Statistical analysis of accident records.

    **Stage 4:** GPS-based spatial analysis and hotspot identification.

    **Stage 5:** Predictive modelling and risk analysis.

    **Stage 6:** AI-powered decision support and reporting.

    ### Intended Users

    - Traffic Police Department
    - Road Safety Researchers
    - Urban Planning Authorities
    - Transport and Safety Analysts

    ### Research Limitation

    A hotspot represents a concentration of recorded accidents.
    Confirming actual risk requires exposure measures such as
    traffic volume, road length and vehicle movement.
    """)

st.divider()

st.caption(
    "Multan Road Accident Intelligence System | "
    "Academic Final Year Project | Under Development"
)
