import streamlit as st
import polars as pl

st.set_page_config(
    page_title="India Air Quality Dashboard",
    page_icon="🌍",
    layout="wide"
)

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #f3f6fb;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Main headings */
h1 {
    color: #102a43 !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #183b56 !important;
    font-weight: 700 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102a43, #164e63);
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

/* KPI metric cards */
div[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 3px 12px rgba(15, 23, 42, 0.06);
}

/* Buttons */
.stDownloadButton button {
    background: #087e8b;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
}

/* Charts and tables */
div[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}

/* Select boxes */
div[data-baseweb="select"] {
    border-radius: 8px;
}

/* Divider */
hr {
    border-color: #dbe5ef;
}

</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    return pl.read_parquet("data/aqi_validated.parquet")

df = load_data()

st.title("🌍 India Air Quality Analysis Dashboard")
st.subheader("Air Quality Insights using CPCB Data")

st.markdown("""
This dashboard presents historical air quality data across India
using data cleaning, analysis and visualization.
""")

total_records = df.height
valid_records = df["AQI"].count()
average_aqi = round(df["AQI"].mean(), 2)
max_aqi = df["AQI"].max()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", f"{total_records:,}")
col2.metric("Valid AQI Records", f"{valid_records:,}")
col3.metric("Average AQI", average_aqi)
col4.metric("Maximum AQI", max_aqi)

st.divider()

st.info(
    "Data Source: Central Pollution Control Board (CPCB), India. "
    "This dashboard uses historical records, not live AQI readings."
)


st.divider()

st.header("📍 Explore AQI by Location")

states = sorted(
    df["State"].drop_nulls().unique().to_list()
)

selected_state = st.selectbox(
    "Select State",
    ["All States"] + states
)

if selected_state != "All States":
    filtered_df = df.filter(pl.col("State") == selected_state)
else:
    filtered_df = df

cities = sorted(
    filtered_df["City"].drop_nulls().unique().to_list()
)

selected_city = st.selectbox(
    "Select City",
    ["All Cities"] + cities
)

if selected_city != "All Cities":
    filtered_df = filtered_df.filter(
        pl.col("City") == selected_city
    )

st.subheader("📅 Filter by Date Range")

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_df = filtered_df.filter(
        pl.col("Date").dt.date().is_between(
            start_date,
            end_date,
            closed="both"
        )
    )

st.subheader("Filtered AQI Statistics")

col1, col2, col3 = st.columns(3)

col1.metric("Records", f"{filtered_df.height:,}")
col2.metric(
    "Average AQI",
    round(filtered_df["AQI"].mean(), 2)
    if filtered_df["AQI"].count() > 0 else "N/A"
)
col3.metric(
    "Maximum AQI",
    filtered_df["AQI"].max()
    if filtered_df["AQI"].count() > 0 else "N/A"
)

st.divider()

st.header("📈 Year-wise AQI Trend")

yearly_data = (
    filtered_df
    .with_columns(
        pl.col("Date").dt.year().alias("Year")
    )
    .group_by("Year")
    .agg(
        pl.col("AQI").mean().round(2).alias("Average AQI")
    )
    .sort("Year")
)

st.line_chart(
    yearly_data,
    x="Year",
    y="Average AQI"
)

st.dataframe(yearly_data, width="stretch")

st.divider()

st.header("📅 Month-wise AQI Trend")

monthly_data = (
    filtered_df
    .with_columns(
        pl.col("Date").dt.month().alias("Month Number")
    )
    .group_by("Month Number")
    .agg(
        pl.col("AQI").mean().round(2).alias("Average AQI")
    )
    .sort("Month Number")
)

month_names = {
    1: "January", 2: "February", 3: "March",
    4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September",
    10: "October", 11: "November", 12: "December"
}

monthly_data = monthly_data.with_columns(
    pl.col("Month Number")
    .replace_strict(month_names)
    .alias("Month")
)

st.line_chart(
    monthly_data,
    x="Month",
    y="Average AQI"
)

st.dataframe(monthly_data, use_container_width=True)

st.divider()

st.header("🧪 Pollutant Analysis")

pollutant_df = pl.read_parquet(
    "data/latest-air-quality-cleaned.parquet"
)

if selected_state != "All States":
    pollutant_df = pollutant_df.filter(
        pl.col("State") == selected_state
    )

if selected_city != "All Cities":
    pollutant_df = pollutant_df.filter(
        pl.col("City") == selected_city
    )

pollutants = [
    "PM2.5 (µg/m³)",
    "PM10 (µg/m³)",
    "NO2 (µg/m³)",
    "SO2 (µg/m³)",
    "CO (mg/m³)",
    "Ozone (µg/m³)",
    "NH3 (µg/m³)"
]

pollutant_summary = pollutant_df.select([
    pl.col(col).mean().round(2).alias(col)
    for col in pollutants
])

pollutant_chart = pollutant_summary.unpivot(
    variable_name="Pollutant",
    value_name="Average Concentration"
)

st.bar_chart(
    pollutant_chart,
    x="Pollutant",
    y="Average Concentration"
)

st.dataframe(
    pollutant_chart,
    use_container_width=True
)

st.caption(
    "Note: CO is measured in mg/m³; other listed pollutants "
    "are measured in µg/m³. Compare values with unit awareness."
)

st.divider()

st.header("🩺 Air Quality Interpretation")

average_aqi = filtered_df["AQI"].mean()

if average_aqi is not None:
    average_aqi = round(average_aqi, 2)

    if average_aqi <= 50:
        category = "Good"
        advisory = "Air quality is good. Minimal health impact is expected."
    elif average_aqi <= 100:
        category = "Satisfactory"
        advisory = "Sensitive individuals may experience minor discomfort."
    elif average_aqi <= 200:
        category = "Moderate"
        advisory = "People with respiratory or heart conditions may experience discomfort."
    elif average_aqi <= 300:
        category = "Poor"
        advisory = "Prolonged exposure may cause breathing discomfort."
    elif average_aqi <= 400:
        category = "Very Poor"
        advisory = "Respiratory discomfort may occur even with prolonged exposure."
    else:
        category = "Severe"
        advisory = "Health impacts may affect everyone. Avoid prolonged outdoor exposure."

    st.metric("Average AQI Category", category)
    st.info(advisory)
else:
    st.warning("No valid AQI readings available for the selected filters.")
st.divider()

st.header("📊 AQI Category Distribution")

category_df = filtered_df.with_columns(
    pl.when(pl.col("AQI Status") == "Above Standard Range")
    .then(pl.lit("Above Standard Range"))
    .when(pl.col("AQI").is_null())
    .then(pl.lit("Missing"))
    .when(pl.col("AQI") <= 50)
    .then(pl.lit("Good"))
    .when(pl.col("AQI") <= 100)
    .then(pl.lit("Satisfactory"))
    .when(pl.col("AQI") <= 200)
    .then(pl.lit("Moderate"))
    .when(pl.col("AQI") <= 300)
    .then(pl.lit("Poor"))
    .when(pl.col("AQI") <= 400)
    .then(pl.lit("Very Poor"))
    .otherwise(pl.lit("Severe"))
    .alias("Category")
)

category_data = (
    category_df.group_by("Category")
    .agg(pl.len().alias("Records"))
    .sort("Records", descending=True)
)

st.bar_chart(
    category_data,
    x="Category",
    y="Records"
)

st.dataframe(category_data, use_container_width=True)

st.divider()

st.header("🏭 Station-wise AQI Analysis")

station_data = (
    filtered_df
    .group_by(["Station Name", "City"])
    .agg([
        pl.col("AQI").mean().round(2).alias("Average AQI"),
        pl.col("AQI").count().alias("Valid Records")
    ])
    .filter(pl.col("Valid Records") > 0)
    .sort("Average AQI", descending=True)
    .head(10)
)

st.subheader("Top 10 Stations by Average AQI")

st.bar_chart(
    station_data,
    x="Station Name",
    y="Average AQI"
)

st.dataframe(station_data, use_container_width=True)

st.divider()

st.header("📥 Download Filtered AQI Data")

download_data = filtered_df.write_csv()

st.download_button(
    label="Download AQI Data as CSV",
    data=download_data,
    file_name="india_aqi_filtered_data.csv",
    mime="text/csv"
)

st.caption(
    "Download contains the records matching your selected filters."
)

st.divider()

st.header("ℹ️ About This Project")


st.divider()

st.markdown("""
<style>
.project-card {
    background: linear-gradient(135deg, #172554, #1e3a5f);
    padding: 25px;
    border-radius: 16px;
    color: white;
    margin-bottom: 15px;
    border: 1px solid #334155;
}
.project-card h3 {
    color: #93c5fd;
}
.project-card p {
    color: #e2e8f0;
    line-height: 1.7;
}
.tech-card {
    background: #f1f5f9;
    color: #172554;
    padding: 16px;
    border-radius: 12px;
    text-align: center;
    font-weight: bold;
    min-height: 75px;
}
.info-card {
    background: #f8fafc;
    border-left: 4px solid #2563eb;
    padding: 16px;
    border-radius: 8px;
    margin-bottom: 10px;
    color: #1e293b;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="project-card">
    <h3>🌍 About the Project</h3>
    <p>
    An interactive data analytics project that explores India's
    historical air quality patterns using Central Pollution
    Control Board (CPCB) data.
    </p>
    <p>
    The goal is to transform raw environmental data into
    meaningful insights through data cleaning, analysis
    and interactive visualizations.
    </p>
</div>
""", unsafe_allow_html=True)

st.subheader("🛠️ Technology Stack")

tech1, tech2, tech3, tech4 = st.columns(4)

with tech1:
    st.markdown('<div class="tech-card">🐍<br>Python</div>', unsafe_allow_html=True)

with tech2:
    st.markdown('<div class="tech-card">📊<br>Polars</div>', unsafe_allow_html=True)

with tech3:
    st.markdown('<div class="tech-card">📈<br>Matplotlib</div>', unsafe_allow_html=True)

with tech4:
    st.markdown('<div class="tech-card">💻<br>Streamlit</div>', unsafe_allow_html=True)

st.write("")

st.subheader("⚙️ Project Workflow")

workflow1, workflow2, workflow3 = st.columns(3)

with workflow1:
    st.markdown("""
    <div class="info-card">
    <b>01 | Data Collection</b>
    <p>CPCB datasets and data inspection.</p>
    </div>
    """, unsafe_allow_html=True)

with workflow2:
    st.markdown("""
    <div class="info-card">
    <b>02 | Data Cleaning</b>
    <p>Missing values, duplicates and validation.</p>
    </div>
    """, unsafe_allow_html=True)

with workflow3:
    st.markdown("""
    <div class="info-card">
    <b>03 | Data Analysis</b>
    <p>City, state, yearly and pollutant analysis.</p>
    </div>
    """, unsafe_allow_html=True)

st.subheader("🔍 Key Analysis")

st.markdown("""
- 📍 City-wise and state-wise AQI analysis
- 📅 Yearly and monthly pollution trends
- 🧪 Pollutant concentration analysis
- 🏭 Monitoring station comparisons
- 📊 AQI category distribution
- 📥 Filtered data export
""")

st.subheader("⚠️ Data Notes & Limitations")

with st.expander("Read methodology and limitations"):
    st.markdown("""
    - The dashboard uses historical data, not live AQI readings.
    - Missing measurements are not replaced with zero.
    - AQI readings above 500 are flagged for investigation.
    - Monthly averages combine all available years.
    - Pollutants have different measurement units.
    - Data quality and coverage may vary across stations.
    """)

st.markdown("""
<div class="project-card">
    <h3>🎓 MSc Data Science Project</h3>
    <p>India Air Quality Analysis Dashboard</p>
    <p>Data Source: Central Pollution Control Board (CPCB), India</p>
    <p>Built using Python | Polars | Streamlit</p>
</div>
""", unsafe_allow_html=True)

