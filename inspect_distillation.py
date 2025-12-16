
import pandas as pd

file_path = 'data/raw/窖池馏酒数据南厂区.xlsx'
try:
    df = pd.read_excel(file_path, nrows=5)
    print("Columns:", df.columns.tolist())
    print("\nFirst 5 rows:")
    print(df.to_string())
    print("\nData Types:")
    print(df.dtypes)
except Exception as e:
    print(f"Error reading file: {e}")
