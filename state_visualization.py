
import polars as pl
import matplotlib.pyplot as plt

df = pl.read_parquet("data/aqi_validated.parquet")

state_data = (
    df.group_by("State")
    .agg(
        pl.col("AQI").mean().round(2).alias("Average AQI")
    )
    .filter(pl.col("Average AQI").is_not_null())
    .sort("Average AQI", descending=True)
    .head(10)
    .sort("Average AQI")
)

states = state_data["State"].to_list()
aqi_values = state_data["Average AQI"].to_list()

plt.figure(figsize=(10, 6))
plt.barh(states, aqi_values)

plt.title("Top 10 States by Average AQI")
plt.xlabel("Average AQI")
plt.ylabel("State")
plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig("data/top_10_states_aqi.png", dpi=300)
plt.show()

print(state_data)
print("State-wise AQI visualization completed!")
