import pandas as pd
from sqlalchemy import create_engine, text
import os

def load_pot_production_from_excel(file_path, db_url):
    """
    Reads an Excel file containing Pot Production Data and loads it into the database.
    Returns the number of records loaded.
    """
    print(f"Reading file: {file_path}")
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        raise Exception(f"Error reading Excel file: {e}")

    # Column Mapping
    column_mapping = {
        'createtime': 'create_time',
        '日期': 'production_date',
        '工单号': 'work_order_no',
        '排次': 'round_no',
        '班次标志': 'shift_mark',
        '班次': 'shift_name',
        '班组': 'team_name',
        '酒醅': 'jiupei_qty',
        '粉粮': 'grain_qty',
        '稻壳': 'husk_qty',
        '高度': 'pot_height',
        '层数': 'pot_layers',
        '压力': 'pressure',
        '甑号': 'pot_no',
        '类型': 'zaopei_type',
        '大类': 'zaopei_category',
        'K1': 'k1',
        'K2': 'k2',
        'L1': 'l1',
        'L2': 'l2',
        'Z': 'z',
        'KLCoefficient': 'kl_coefficient',
        'S12': 's12',
        'S3': 's3',
        'S4': 's4',
        '装甑效率': 'efficiency',
        '车间': 'workshop_name',
        '小组': 'group_name',
        '产线': 'line_name',
        '生产甑号': 'production_pot_no',
        '产线编号': 'line_code',
        '班组小组ID': 'team_group_id',
        '班组ID': 'team_id',
        '车间编号': 'workshop_code',
        '配料开始时间': 'ingredient_start_time',
        '配料结束时间': 'ingredient_end_time',
        '装甑开始时间': 'load_start_time',
        '装甑结束时间': 'load_end_time',
        '酒头开始时间': 'head_start_time',
        '酒头结束时间': 'head_end_time',
        '一级酒开始时间': 'level1_start_time',
        '一级酒结束时间': 'level1_end_time',
        '二级酒开始时间': 'level2_start_time',
        '二级酒结束时间': 'level2_end_time',
        '三级酒开始时间': 'level3_start_time',
        '三级酒结束时间': 'level3_end_time',
        '酒尾开始时间': 'tail_start_time',
        '酒尾结束时间': 'tail_end_time',
        '蒸煮开始时间': 'steam_start_time',
        '蒸煮结束时间': 'steam_end_time',
        '打量水开始时间': 'water_start_time',
        '打量水结束时间': 'water_end_time',
        '焖料开始时间': 'stew_start_time',
        '焖料结束时间': 'stew_end_time',
        '圆汽开始时间': 'steam_round_start_time',
        '圆汽结束时间': 'steam_round_end_time'
    }

    # Fix encoding issues before renaming
    # Replace "??" with "楂" in relevant columns if they exist in the raw dataframe
    if '类型' in df.columns:
        df['类型'] = df['类型'].astype(str).str.replace('??', '楂', regex=False)
    if '大类' in df.columns:
        df['大类'] = df['大类'].astype(str).str.replace('??', '楂', regex=False)

    # Rename columns

    # Rename columns
    df = df.rename(columns=column_mapping)
    
    # Select only columns that exist in the database table mapping
    valid_columns = list(column_mapping.values())
    
    # Filter columns that are present in df
    cols_to_keep = [c for c in valid_columns if c in df.columns]
    df_to_save = df[cols_to_keep]

    # Convert timestamps/dates
    if 'production_date' in df_to_save.columns:
         df_to_save['production_date'] = pd.to_datetime(df_to_save['production_date']).dt.date

    engine = create_engine(db_url)
    
    # Use to_sql with if_exists='append'
    df_to_save.to_sql('pot_production_data', engine, if_exists='append', index=False)
    
    return len(df_to_save)
