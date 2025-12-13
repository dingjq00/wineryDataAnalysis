import openpyxl
import sys

def get_headers(file_path):
    try:
        wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
        ws = wb.active
        # Read only the first row
        for row in ws.iter_rows(min_row=1, max_row=1, values_only=True):
            print(list(row))
            break
        wb.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    get_headers('data/raw/品评数据.xlsx')
