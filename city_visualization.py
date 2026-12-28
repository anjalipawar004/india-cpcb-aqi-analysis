
import polars as pl
import matplotlib.pyplot as plt

df = pl.read_parquet("data/aqi_validated.parquet")

city_data = (
    df.group_by("City")
    .agg(pl.col("AQI").mean().round(2).alias("Average AQI"))
    .filter(pl.col("Average AQI").is_not_null())
    .sort("Average AQI", descending=True)
    .head(10)
    .sort("Average AQI")
)

cities = city_data["City"].to_list()
aqi_values = city_data["Average AQI"].to_list()

plt.figure(figsize=(10, 6))
plt.barh(cities, aqi_values)

plt.title("Top 10 Cities by Average AQI")
plt.xlabel("Average AQI")
plt.ylabel("City")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig("data/top_10_cities_aqi.png", dpi=300)
plt.show()

print("City-wise AQI visualization completed!")
