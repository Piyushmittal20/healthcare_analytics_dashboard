"""
Healthcare Analytics Dashboard
Streamlit + Plotly + TextBlob

Run:
    streamlit run app.py
"""

import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from textblob import TextBlob
from datetime import datetime
import nltk

for corpus in ["punkt", "punkt_tab", "averaged_perceptron_tagger_eng",
               "wordnet", "conll2000", "movie_reviews"]:
    try:
        nltk.download(corpus, quiet=True)
    except Exception:
        pass
# --------------------------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Healthcare Analytics Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = os.path.join("data", "patient_feedback.csv")

# --------------------------------------------------------------------------
# STYLING
# --------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .main { background-color: #0e1117; }
    .metric-card {
        background: linear-gradient(135deg, #1f2937 0%, #111827 100%);
        border-radius: 12px;
        padding: 18px;
        border: 1px solid #2d3748;
    }
    h1, h2, h3 { font-family: 'Segoe UI', sans-serif; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #1f2937;
        border-radius: 8px 8px 0 0;
        padding: 8px 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# DATA LOADING
# --------------------------------------------------------------------------
@st.cache_data
def load_data(path):
    if not os.path.exists(path):
        return None
    df = pd.read_csv(path, parse_dates=["visit_date"])
    return df


@st.cache_data
def analyze_sentiment(df):
    """Run TextBlob sentiment analysis on feedback_text column."""
    df = df.copy()
    polarities, subjectivities, labels = [], [], []
    for text in df["feedback_text"].astype(str):
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        polarities.append(polarity)
        subjectivities.append(subjectivity)
        if polarity > 0.1:
            labels.append("Positive")
        elif polarity < -0.1:
            labels.append("Negative")
        else:
            labels.append("Neutral")
    df["polarity"] = polarities
    df["subjectivity"] = subjectivities
    df["sentiment"] = labels
    return df


def get_top_keywords(texts, top_n=15):
    """Very simple keyword frequency extractor (no extra NLP deps)."""
    stopwords = set(
        """the a an and or but if is was were be been being of to in on at for
        with as by from this that it its i my me was were felt not did
        very during about into over""".split()
    )
    freq = {}
    for text in texts:
        blob = TextBlob(str(text).lower())
        for word in blob.words:
            w = word.strip()
            if len(w) < 3 or w in stopwords or not w.isalpha():
                continue
            freq[w] = freq.get(w, 0) + 1
    sorted_items = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:top_n]
    return pd.DataFrame(sorted_items, columns=["keyword", "count"])


# --------------------------------------------------------------------------
# SIDEBAR - DATA SOURCE + FILTERS
# --------------------------------------------------------------------------
st.sidebar.title("🏥 Dashboard Controls")

uploaded_file = st.sidebar.file_uploader(
    "Upload your own patient feedback CSV", type=["csv"]
)

if uploaded_file is not None:
    raw_df = pd.read_csv(uploaded_file, parse_dates=["visit_date"])
else:
    raw_df = load_data(DATA_PATH)

if raw_df is None:
    st.error(
        "No data found. Run `python generate_data.py` first, "
        "or upload a CSV with the required columns from the sidebar."
    )
    st.stop()

required_cols = {
    "patient_id", "visit_date", "department", "doctor", "age",
    "gender", "wait_time_minutes", "satisfaction_score", "feedback_text",
}
missing = required_cols - set(raw_df.columns)
if missing:
    st.error(f"Uploaded file is missing required columns: {missing}")
    st.stop()

df = analyze_sentiment(raw_df)

st.sidebar.markdown("---")
st.sidebar.subheader("Filters")

departments = sorted(df["department"].unique())
selected_departments = st.sidebar.multiselect(
    "Department", departments, default=departments
)

min_date, max_date = df["visit_date"].min(), df["visit_date"].max()
date_range = st.sidebar.date_input(
    "Visit date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

sentiment_options = ["Positive", "Neutral", "Negative"]
selected_sentiments = st.sidebar.multiselect(
    "Sentiment", sentiment_options, default=sentiment_options
)

# Apply filters
mask = (
    df["department"].isin(selected_departments)
    & df["sentiment"].isin(selected_sentiments)
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    mask &= (df["visit_date"] >= start) & (df["visit_date"] <= end)

filtered = df[mask].copy()

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing {len(filtered)} of {len(df)} total records")

# --------------------------------------------------------------------------
# HEADER
# --------------------------------------------------------------------------
st.title("🏥 Healthcare Analytics & Patient Sentiment Dashboard")
st.caption(
    "Patient experience analytics powered by Streamlit, Plotly, and TextBlob NLP"
)

if filtered.empty:
    st.warning("No records match the current filters. Adjust filters in the sidebar.")
    st.stop()

# --------------------------------------------------------------------------
# KPI ROW
# --------------------------------------------------------------------------
col1, col2, col3, col4, col5 = st.columns(5)

avg_satisfaction = filtered["satisfaction_score"].mean()
avg_wait = filtered["wait_time_minutes"].mean()
avg_polarity = filtered["polarity"].mean()
pct_positive = (filtered["sentiment"] == "Positive").mean() * 100
total_patients = filtered["patient_id"].nunique()

col1.metric("Total Patients", f"{total_patients:,}")
col2.metric("Avg Satisfaction", f"{avg_satisfaction:.2f} / 5")
col3.metric("Avg Wait Time", f"{avg_wait:.0f} min")
col4.metric("Avg Sentiment Polarity", f"{avg_polarity:+.2f}")
col5.metric("% Positive Feedback", f"{pct_positive:.1f}%")

st.markdown("---")

# --------------------------------------------------------------------------
# TABS
# --------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Overview", "💬 Sentiment Analysis", "🏢 Department Insights", "📋 Raw Data"]
)

# ---------------- TAB 1: OVERVIEW ----------------
with tab1:
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Patient Volume by Department")
        vol = filtered["department"].value_counts().reset_index()
        vol.columns = ["department", "count"]
        fig = px.bar(
            vol, x="department", y="count", color="count",
            color_continuous_scale="Blues", text="count",
        )
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Patients")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Overall Sentiment Distribution")
        sent_counts = filtered["sentiment"].value_counts().reset_index()
        sent_counts.columns = ["sentiment", "count"]
        color_map = {"Positive": "#2ecc71", "Neutral": "#f1c40f", "Negative": "#e74c3c"}
        fig = px.pie(
            sent_counts, names="sentiment", values="count",
            color="sentiment", color_discrete_map=color_map, hole=0.45,
        )
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        st.subheader("Satisfaction Trend Over Time")
        trend = (
            filtered.set_index("visit_date")
            .resample("W")["satisfaction_score"]
            .mean()
            .reset_index()
        )
        fig = px.line(
            trend, x="visit_date", y="satisfaction_score", markers=True,
        )
        fig.update_traces(line_color="#3498db")
        fig.update_layout(yaxis_title="Avg Satisfaction (1-5)", xaxis_title="Week")
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        st.subheader("Wait Time vs Satisfaction")
        fig = px.scatter(
            filtered, x="wait_time_minutes", y="satisfaction_score",
            color="sentiment", color_discrete_map=color_map,
            size="wait_time_minutes", opacity=0.7,
            hover_data=["department", "doctor"],
        )
        fig.update_layout(
            xaxis_title="Wait Time (minutes)", yaxis_title="Satisfaction Score"
        )
        st.plotly_chart(fig, use_container_width=True)

# ---------------- TAB 2: SENTIMENT ANALYSIS ----------------
with tab2:
    st.subheader("Sentiment Polarity Distribution")
    fig = px.histogram(
        filtered, x="polarity", nbins=30, color="sentiment",
        color_discrete_map=color_map,
    )
    fig.update_layout(xaxis_title="Polarity (-1 = Negative, +1 = Positive)")
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Polarity vs Subjectivity")
        fig = px.scatter(
            filtered, x="subjectivity", y="polarity", color="sentiment",
            color_discrete_map=color_map, hover_data=["department", "feedback_text"],
        )
        fig.update_layout(
            xaxis_title="Subjectivity (0 = Fact, 1 = Opinion)",
            yaxis_title="Polarity",
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Top Keywords in Feedback")
        kw_df = get_top_keywords(filtered["feedback_text"])
        fig = px.bar(
            kw_df.sort_values("count"), x="count", y="keyword",
            orientation="h", color="count", color_continuous_scale="Tealgrn",
        )
        fig.update_layout(showlegend=False, yaxis_title="", xaxis_title="Frequency")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sample Feedback by Sentiment")
    sel_sent = st.radio(
        "Choose sentiment to preview", sentiment_options, horizontal=True
    )
    sample = filtered[filtered["sentiment"] == sel_sent][
        ["visit_date", "department", "doctor", "feedback_text", "polarity"]
    ].sort_values("polarity", ascending=(sel_sent == "Negative")).head(8)
    st.dataframe(sample, use_container_width=True, hide_index=True)

# ---------------- TAB 3: DEPARTMENT INSIGHTS ----------------
with tab3:
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Avg Satisfaction by Department")
        dept_sat = (
            filtered.groupby("department")["satisfaction_score"]
            .mean()
            .reset_index()
            .sort_values("satisfaction_score", ascending=False)
        )
        fig = px.bar(
            dept_sat, x="department", y="satisfaction_score",
            color="satisfaction_score", color_continuous_scale="RdYlGn",
        )
        fig.update_layout(xaxis_title="", yaxis_title="Avg Satisfaction")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Sentiment Mix by Department")
        mix = (
            filtered.groupby(["department", "sentiment"])
            .size()
            .reset_index(name="count")
        )
        fig = px.bar(
            mix, x="department", y="count", color="sentiment",
            color_discrete_map=color_map, barmode="stack",
        )
        fig.update_layout(xaxis_title="", yaxis_title="Patients")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Wait Time Distribution by Department")
    fig = px.box(
        filtered, x="department", y="wait_time_minutes", color="department",
    )
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Wait Time (min)")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Doctor-Level Performance")
    doc_stats = (
        filtered.groupby(["department", "doctor"])
        .agg(
            patients=("patient_id", "nunique"),
            avg_satisfaction=("satisfaction_score", "mean"),
            avg_wait=("wait_time_minutes", "mean"),
            avg_polarity=("polarity", "mean"),
        )
        .reset_index()
        .sort_values("avg_satisfaction", ascending=False)
    )
    doc_stats["avg_satisfaction"] = doc_stats["avg_satisfaction"].round(2)
    doc_stats["avg_wait"] = doc_stats["avg_wait"].round(1)
    doc_stats["avg_polarity"] = doc_stats["avg_polarity"].round(2)
    st.dataframe(doc_stats, use_container_width=True, hide_index=True)

# ---------------- TAB 4: RAW DATA ----------------
with tab4:
    st.subheader("Filtered Raw Data")
    st.dataframe(
        filtered.sort_values("visit_date", ascending=False),
        use_container_width=True,
        hide_index=True,
    )
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered data as CSV",
        data=csv,
        file_name="filtered_patient_feedback.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption(
    f"Dashboard generated on {datetime.now().strftime('%Y-%m-%d %H:%M')} | "
    "Built with Streamlit, Plotly & TextBlob"
)
