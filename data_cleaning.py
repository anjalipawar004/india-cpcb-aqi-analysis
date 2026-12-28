
import polars as pl

# Load original dataset
df = pl.read_parquet("data/latest-air-quality.parquet")

print("Original dataset shape:", df.shape)

# Calculate missing values
total_rows = df.height

missing_report = pl.DataFrame({
    "Column": df.columns,
    "Missing Values": [df[col].null_count() for col in df.columns],
    "Missing Percentage": [
        round(df[col].null_count() / total_rows * 100, 2)
        for col in df.columns
    ]
})

# Save missing value report
missing_report.write_csv("data/missing_values_report.csv")

# Identify completely empty columns
empty_columns = [
    col for col in df.columns
    if df[col].null_count() == total_rows
]

print("Completely empty columns:", empty_columns)

# Remove completely empty columns only
cleaned_df = df.drop(empty_columns)

# Save cleaned dataset
cleaned_df.write_parquet("data/latest-air-quality-cleaned.parquet")

print("Cleaning completed!")
print("Cleaned dataset shape:", cleaned_df.shape)
print("Removed columns:", empty_columns)
