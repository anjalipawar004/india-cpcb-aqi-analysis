
import polars as pl
import matplotlib.pyplot as plt

df = pl.read_parquet("data/aqi_validated.parquet")

df = df.with_columns(
    pl.when(pl.col("AQI").is_null())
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
    .when(pl.col("AQI") <= 500)
    .then(pl.lit("Severe"))
    .otherwise(pl.lit("Above Standard Range"))
    .alias("Category")
)

category_data = (
    df.group_by("Category")
    .agg(pl.len().alias("Records"))
    .sort("Records", descending=True)
)

labels = category_data["Category"].to_list()
values = category_data["Records"].to_list()

plt.figure(figsize=(10, 6))
plt.bar(labels, values)

plt.title("AQI Category Distribution in India")
plt.xlabel("AQI Category")
plt.ylabel("Number of Records")
plt.xticks(rotation=30)
plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig("data/aqi_category_distribution.png", dpi=300)
plt.show()

print(category_data)
print("AQI category visualization completed!")
