import pandas as pd
from pathlib import Path

# Path to your original CSV file
file_path = Path(r"C:\Users\micah\Desktop\Coding\CyberSecurity1\Data\datasets\brazilian-malware\brazilian-malware.csv")

# Read the CSV
df = pd.read_csv(file_path)

# Find the midpoint
midpoint = len(df) // 2

# Split the CSV into two halves
first_half = df.iloc[:midpoint]
second_half = df.iloc[midpoint:]

# Create output file paths in the same folder
first_path = file_path.parent / "1Half.csv"
second_path = file_path.parent / "2Half.csv"

# Save both halves
first_half.to_csv(first_path, index=False)
second_half.to_csv(second_path, index=False)

print(f"Saved: {first_path} ({len(first_half)} rows)")
print(f"Saved: {second_path} ({len(second_half)} rows)")