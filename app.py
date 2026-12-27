import pandas as pd
import streamlit as st

st.set_page_config(page_title="10-K Risk Factors Tracker", layout="wide")

st.title("10-K Risk Factors Tracker")
st.caption(
    "How the risk language in SEC 10-K filings changed from 2022 to 2026 "
    "for 10 large US companies. Source: SEC EDGAR."
)


@st.cache_data
def load():
    data = pd.read_csv("results/keyword_rates.csv")
    data["filing_year"] = data["filing_year"].astype(str)  # stops "2,022" formatting
    return data


df = load()
terms = [c for c in df.columns if c not in ("company", "fiscal_year", "filing_year", "words")]

# ---- Sidebar controls ----
st.sidebar.header("Filters")
term = st.sidebar.selectbox("Keyword", terms, index=terms.index("AI") if "AI" in terms else 0)
all_companies = sorted(df["company"].unique())
companies = st.sidebar.multiselect("Companies", all_companies, default=all_companies)

sub = df[df["company"].isin(companies)]
if sub.empty:
    st.warning("Select at least one company.")
    st.stop()

# ---- Headline numbers ----
avg = sub.groupby("filing_year")[term].mean()
first, last = avg.index.min(), avg.index.max()
c1, c2, c3 = st.columns(3)
c1.metric(f"Avg in {first} filings", f"{avg[first]:.1f}")
c2.metric(f"Avg in {last} filings", f"{avg[last]:.1f}")
change = (avg[last] / avg[first]) if avg[first] > 0 else float("nan")
c3.metric("Change", f"{change:.1f}x" if change == change else "n/a")
st.caption("Values are mentions per 10,000 words of the Risk Factors section.")

# ---- Charts ----
left, right = st.columns(2)
with left:
    st.subheader(f"'{term}': average across selected companies")
    st.line_chart(avg)
with right:
    st.subheader(f"'{term}': by company")
    st.line_chart(sub.pivot_table(index="filing_year", columns="company", values=term))

# ---- All keywords at a glance ----
st.subheader("All keywords, average by filing year")
st.line_chart(sub.groupby("filing_year")[terms].mean())

# ---- Section length ----
st.subheader("Length of the Risk Factors section (words)")
st.line_chart(sub.pivot_table(index="filing_year", columns="company", values="words"))

with st.expander("Show the data table"):
    st.dataframe(sub.sort_values(["company", "filing_year"]), use_container_width=True)

st.info(
    "Caveats: 10 large companies only, so these are not conclusions about companies in general. "
    "Microsoft and Nvidia sell AI products, so their AI mentions are not only risk language. "
    "Timing patterns do not prove cause."
)