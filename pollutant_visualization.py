
import polars as pl
import matplotlib.pyplot as plt

df = pl.read_parquet("data/latest-air-quality-cleaned.parquet")

pollutants = [
    "PM2.5 (µg/m³)",
    "PM10 (µg/m³)",
    "NO2 (µg/m³)",
    "SO2 (µg/m³)",
    "CO (mg/m³)",
    "Ozone (µg/m³)",
    "NH3 (µg/m³)"
]

pollutant_data = df.select([
    pl.col(col).mean().round(2).alias(col)
    for col in pollutants
])

labels = pollutants
values = [
    pollutant_data[col][0]
    for col in pollutants
]

plt.figure(figsize=(11, 6))
plt.bar(labels, values)

plt.title("Average Pollutant Concentration")
plt.xlabel("Pollutants")
plt.ylabel("Average Concentration")
plt.xticks(rotation=35)
plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig("data/pollutant_average_comparison.png", dpi=300)
plt.show()

print(pollutant_data)
print("Pollutant visualization completed!")
