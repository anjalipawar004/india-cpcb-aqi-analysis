
import polars as pl
import matplotlib.pyplot as plt

# Load validated AQI dataset
df = pl.read_parquet("data/aqi_validated.parquet")

# Extract year
df = df.with_columns(
    pl.col("Date").dt.year().alias("Year")
)

# Year-wise average AQI
year_data = (
    df.group_by("Year")
    .agg(
        pl.col("AQI").mean().round(2).alias("Average AQI")
    )
    .sort("Year")
)

# Convert to Python lists
years = year_data["Year"].to_list()
aqi_values = year_data["Average AQI"].to_list()

# Create line chart
plt.figure(figsize=(10, 5))
plt.plot(years, aqi_values, marker="o")

plt.title("Year-wise Average AQI in India")
plt.xlabel("Year")
plt.ylabel("Average AQI")
plt.xticks(years, rotation=45)
plt.grid(True)

plt.tight_layout()

# Save chart
plt.savefig("data/yearly_aqi_trend.png", dpi=300)

plt.show()

print("Year-wise AQI visualization completed!")
