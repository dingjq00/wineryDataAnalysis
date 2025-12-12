import pandas as pd

file_path = 'data/raw/南厂区报警详情.xlsx'
try:
    xl = pd.ExcelFile(file_path)
    print("Sheet names:", xl.sheet_names)
except Exception as e:
    print(f"Error reading file: {e}")
