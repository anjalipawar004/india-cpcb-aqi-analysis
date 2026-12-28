
import polars as pl

# Load cleaned dataset
df = pl.read_parquet("data/latest-air-quality-cleaned.parquet")

# City-wise pollutant analysis
city_pollutants = (
    df.group_by(["State", "City"])
    .agg([
        pl.col("PM2.5 (µg/m³)")
        .mean()
        .round(2)
        .alias("Average PM2.5"),

        pl.col("PM10 (µg/m³)")
        .mean()
        .round(2)
        .alias("Average PM10"),

        pl.col("PM2.5 (µg/m³)")
        .count()
        .alias("PM2.5 Valid Records"),

        pl.col("PM10 (µg/m³)")
        .count()
        .alias("PM10 Valid Records")
    ])
)

# Sort by PM2.5
city_pollutants = city_pollutants.sort(
    "Average PM2.5",
    descending=True
)

# Display top 10 cities
print("\nTOP 10 CITIES BY AVERAGE PM2.5")
print(city_pollutants.head(10))

# Export report
city_pollutants.write_csv(
    "data/city_pollutant_analysis.csv"
)

print("\nCity-wise pollutant analysis completed!")
