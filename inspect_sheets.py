import pandas as pd

file_path = 'data/raw/车间异常处理统计.xlsx'
try:
    xl = pd.ExcelFile(file_path)
    print("Sheet names:", xl.sheet_names)
    
    if len(xl.sheet_names) > 1:
        print("\n--- Sheet 2 Analysis ---")
        df2 = pd.read_excel(file_path, sheet_name=1, nrows=5)
        print("Columns:", df2.columns.tolist())
        print(df2.to_string())
        
    if len(xl.sheet_names) > 2:
        print("\n--- Sheet 3 Analysis ---")
        df3 = pd.read_excel(file_path, sheet_name=2, nrows=5)
        print("Columns:", df3.columns.tolist())
        print(df3.to_string())
        
except Exception as e:
    print(f"Error reading file: {e}")
