import pandas as pd

# Read the Excel file
df = pd.read_excel('data/raw/各车间转排时间.xlsx')

print("=" * 80)
print("FILE STRUCTURE ANALYSIS")
print("=" * 80)
print(f"\nShape: {df.shape}")
print(f"\nColumns ({len(df.columns)}):")
for i, col in enumerate(df.columns):
    print(f"  {i+1}. {col}")

print(f"\nData Types:")
print(df.dtypes)

print(f"\nFirst 10 Rows:")
print(df.head(10).to_string())

print(f"\nUnique Values per Column:")
for col in df.columns:
    unique_count = df[col].nunique()
    print(f"  {col}: {unique_count} unique values")
