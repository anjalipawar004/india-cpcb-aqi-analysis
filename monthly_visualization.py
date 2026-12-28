
import polars as pl
import matplotlib.pyplot as plt
import calendar

df = pl.read_parquet("data/aqi_validated.parquet")

monthly_data = (
    df.with_columns(
        pl.col("Date").dt.month().alias("Month Number")
    )
    .group_by("Month Number")
    .agg(
        pl.col("AQI").mean().round(2).alias("Average AQI")
    )
    .sort("Month Number")
)

months = [
    calendar.month_abbr[int(m)]
    for m in monthly_data["Month Number"].to_list()
]

aqi_values = monthly_data["Average AQI"].to_list()

plt.figure(figsize=(10, 5))
plt.plot(months, aqi_values, marker="o")

plt.title("Month-wise Average AQI Trend")
plt.xlabel("Month")
plt.ylabel("Average AQI")
plt.grid(True, linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig("data/monthly_aqi_trend.png", dpi=300)
plt.show()

print(monthly_data)
print("Monthly AQI visualization completed!")
