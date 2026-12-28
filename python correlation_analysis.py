
import polars as pl
import matplotlib.pyplot as plt

# Load cleaned air quality dataset
df = pl.read_parquet(
    "data/latest-air-quality-cleaned.parquet"
)

# Select PM2.5 and PM10 columns
analysis_df = df.select([
    "PM2.5 (µg/m³)",
    "PM10 (µg/m³)"
]).drop_nulls()

# Calculate correlation
correlation = analysis_df.select(
    pl.corr(
        "PM2.5 (µg/m³)",
        "PM10 (µg/m³)"
    )
).item()

print("PM2.5 vs PM10 Correlation:", round(correlation, 3))
print("Valid paired records:", analysis_df.height)

# Scatter plot
plt.figure(figsize=(9, 6))

plt.scatter(
    analysis_df["PM2.5 (µg/m³)"].to_list(),
    analysis_df["PM10 (µg/m³)"].to_list(),
    alpha=0.3
)

plt.title("PM2.5 vs PM10 Correlation Analysis")
plt.xlabel("PM2.5 Concentration (µg/m³)")
plt.ylabel("PM10 Concentration (µg/m³)")
plt.grid(True, linestyle="--", alpha=0.4)

plt.tight_layout()

plt.savefig(
    "data/pm25_pm10_correlation.png",
    dpi=300
)

plt.show()

print("Correlation analysis completed!")