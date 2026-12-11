
import os
import glob
import streamlit as st
import pandas as pd
import streamlit.components.v1 as components

from agent_tools import (
    analyze_dataset,
    answer_question,
    compare_years,
    find_top_categories
)

st.set_page_config(
    page_title="Multan Road Accident Intelligence",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 Multan Road Accident Intelligence")
st.caption(
    "Statistical Analysis and Risk Prediction of Road Accidents | "
    "Traffic Police Multan"
)

# SESSION DATA
if "datasets" not in st.session_state:
    st.session_state.datasets = {}

datasets = st.session_state.datasets


def read_file(file):
    try:
        if file.name.lower().endswith(".csv"):
            return pd.read_csv(file)
        if file.name.lower().endswith(".xlsx"):
            return pd.read_excel(file)
    except Exception as e:
        st.error(f"Error reading {file.name}: {e}")
    return None


# SIDEBAR
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Section",
    [
        "Dashboard",
        "Upload Data",
        "Stage 3 - Statistical Analysis",
        "Stage 4 - GPS Hotspot Map",
        "AI Agent",
        "About Project"
    ]
)


# DASHBOARD
if page == "Dashboard":

    st.header("Project Dashboard")

    if datasets:
        combined = pd.concat(
            datasets.values(),
            ignore_index=True
        )

        c1, c2, c3 = st.columns(3)
        c1.metric("Loaded Datasets", len(datasets))
        c2.metric("Total Records", len(combined))
        c3.metric("Total Columns", len(combined.columns))

        st.subheader("Available Datasets")

        for name, df in datasets.items():
            st.write(f"**{name}** — {len(df)} records")

        st.subheader("Data Preview")
        st.dataframe(combined.head(10), use_container_width=True)

    else:
        st.info("Upload accident datasets to begin analysis.")


# UPLOAD DATA
elif page == "Upload Data":

    st.header("Upload Accident Datasets")

    uploaded_files = st.file_uploader(
        "Upload accident CSV or Excel files",
        type=["csv", "xlsx"],
        accept_multiple_files=True
    )

    if uploaded_files:
        for file in uploaded_files:
            df = read_file(file)

            if df is not None:
                datasets[file.name] = df

        st.session_state.datasets = datasets
        st.success("Datasets loaded successfully.")

    if datasets:
        st.subheader("Loaded Files")

        for name, df in datasets.items():
            st.write(f"**{name}** — {len(df)} records")

    if st.button("Clear Uploaded Data"):
        st.session_state.datasets = {}
        st.rerun()


# STAGE 3
elif page == "Stage 3 - Statistical Analysis":

    st.header("Stage 3: Statistical Analysis")

    if not datasets:
        st.warning("Please upload accident datasets first.")

    else:
        selected_file = st.selectbox(
            "Select Dataset",
            list(datasets.keys())
        )

        df = datasets[selected_file]
        summary = analyze_dataset(df)

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Records", summary["total_records"])
        c2.metric("Total Columns", summary["total_columns"])
        c3.metric("Duplicate Records", summary["duplicate_records"])

        st.subheader("Dataset Preview")
        st.dataframe(df.head(20), use_container_width=True)

        st.subheader("Missing Values")
        missing = df.isnull().sum()
        missing = missing[missing > 0]

        if len(missing):
            st.dataframe(
                missing.rename("Missing Count"),
                use_container_width=True
            )
        else:
            st.success("No missing values detected.")

        st.subheader("Statistical Summary")
        numeric = df.select_dtypes(include="number")

        if not numeric.empty:
            st.dataframe(
                numeric.describe().T,
                use_container_width=True
            )
        else:
            st.info("No numeric columns found.")

        st.subheader("Category Analysis")

        categorical_columns = df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()

        if categorical_columns:
            selected_column = st.selectbox(
                "Select category column",
                categorical_columns
            )

            top_values = find_top_categories(
                df,
                selected_column
            )

            if isinstance(top_values, dict) and "error" not in top_values:
                st.bar_chart(pd.Series(top_values))

        st.subheader("Dataset Comparison")

        comparison = compare_years(datasets)

        st.dataframe(
            pd.DataFrame(
                list(comparison.items()),
                columns=["Dataset", "Record Count"]
            ),
            use_container_width=True
        )


# STAGE 4 MAP
elif page == "Stage 4 - GPS Hotspot Map":

    st.header("Stage 4: GPS Hotspot Map")

    map_path = "Multan_Hotspot_Map.html"

    if os.path.exists(map_path):
        with open(map_path, "r", encoding="utf-8") as f:
            map_html = f.read()

        components.html(
            map_html,
            height=750,
            scrolling=True
        )

    else:
        st.warning(
            "The original hotspot map HTML file was not found "
            "in the application folder."
        )

        map_file = st.file_uploader(
            "Upload Multan_Hotspot_Map.html",
            type=["html"]
        )

        if map_file:
            map_html = map_file.read().decode(
                "utf-8",
                errors="replace"
            )

            components.html(
                map_html,
                height=750,
                scrolling=True
            )


# AI AGENT
elif page == "AI Agent":

    st.header("🤖 Multan Accident Intelligence Agent")

    st.write(
        "Ask questions about your uploaded accident datasets. "
        "The agent analyzes available data and provides evidence-based answers."
    )

    if not datasets:
        st.warning(
            "Please upload the accident datasets first "
            "using the Upload Data section."
        )

    else:
        question = st.text_area(
            "Ask your question",
            placeholder=(
                "Examples:\n"
                "How many accident records are available?\n"
                "How many missing values are present?\n"
                "Which dataset has the most records?\n"
                "How many duplicate records exist?"
            )
        )

        if st.button("Analyze Question", type="primary"):

            if question.strip():

                with st.spinner("Analyzing available accident data..."):

                    try:
                        result = answer_question(
                            question,
                            datasets
                        )

                        st.subheader("Agent Response")
                        st.write(result["answer"])

                        st.subheader("Supporting Evidence")

                        if result.get("evidence"):
                            for item in result["evidence"]:
                                st.write(f"• {item}")
                        else:
                            st.info("No additional evidence returned.")

                        st.subheader("Limitations")
                        st.caption(result.get("limitation", "Not specified."))

                    except Exception as e:
                        st.error(f"Agent error: {e}")

            else:
                st.warning("Please enter a question.")

        st.divider()
        st.subheader("Available Analysis Tools")

        st.write("""
        - Dataset summary
        - Missing value analysis
        - Duplicate record detection
        - Category frequency analysis
        - GPS coordinate validation through analysis tools
        - Dataset record-count comparison
        """)


# ABOUT PROJECT
elif page == "About Project":

    st.header("About the Project")

    st.write("""
    **Project Title:**

    Statistical Analysis and Risk Prediction of Road Accidents:
    A Data-Driven Decision Support System for Traffic Police Multan.

    **Study Area:** Multan, Pakistan

    **Study Period:** 2023–2025

    **Project Stages:**

    1. Accident data collection
    2. Data preparation and cleaning
    3. Statistical analysis
    4. GPS mapping and candidate accident concentration locations
    5. Decision-support and AI agent development

    **Technologies:**

    Python, Streamlit, Pandas, NumPy, Plotly,
    Scikit-learn, HTML, CSS and JavaScript.

    **Important Limitation:**

    Accident counts and mapped concentrations alone do not
    establish actual road risk rates. Traffic exposure data
    is needed for reliable risk-rate estimation.
    """)

    st.info(
        "The current AI Agent performs data-driven analysis. "
        "A trained and validated accident-risk prediction model "
        "is a separate development task."
    )


st.sidebar.divider()
st.sidebar.caption("Multan Road Accident Intelligence | FYP")
