import pandas as pd
from sqlalchemy import create_engine, text

def get_alert_details(db_url, workshop=None, alert_level=None, process_stage=None, alert_parameter=None, start_date=None, end_date=None):
    """
    Query alert_details table with optional filters.
    """
    engine = create_engine(db_url)
    
    query = "SELECT * FROM alert_details WHERE 1=1"
    params = {}
    
    if workshop and workshop != "All":
        query += " AND workshop = :workshop"
        params['workshop'] = workshop
        
    if alert_level and alert_level != "All":
        query += " AND alert_level = :alert_level"
        params['alert_level'] = alert_level
        
    if process_stage and process_stage != "All":
        query += " AND process_stage = :process_stage"
        params['process_stage'] = process_stage
        
    if alert_parameter and alert_parameter != "All":
        query += " AND alert_parameter = :alert_parameter"
        params['alert_parameter'] = alert_parameter
        
    if start_date:
        query += " AND alert_time >= :start_date"
        params['start_date'] = start_date
        
    if end_date:
        # Assuming end_date is inclusive for the day
        query += " AND alert_time <= :end_date"
        params['end_date'] = end_date
        
    query += " ORDER BY alert_time DESC"
    
    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn, params=params)
        
    return df

def get_unique_values(db_url, column):
    """Get unique values for a column to populate dropdowns"""
    engine = create_engine(db_url)
    query = f"SELECT DISTINCT {column} FROM alert_details ORDER BY {column}"
    with engine.connect() as conn:
        result = conn.execute(text(query))
        values = [row[0] for row in result if row[0] is not None]
    return values

def get_workshop_stats(db_url, workshop, start_date=None, end_date=None):
    """
    Get aggregated statistics for a specific workshop.
    """
    engine = create_engine(db_url)
    params = {'workshop': workshop}
    
    date_filter = ""
    if start_date:
        date_filter += " AND alert_time >= :start_date"
        params['start_date'] = start_date
    if end_date:
        date_filter += " AND alert_time <= :end_date"
        params['end_date'] = end_date
        
    with engine.connect() as conn:
        # 1. Total Alerts
        total_query = text(f"SELECT count(*) FROM alert_details WHERE workshop = :workshop {date_filter}")
        total_alerts = conn.execute(total_query, params).scalar()
        
        # 2. Alerts by Day (Trend)
        trend_query = text(f"""
            SELECT date_trunc('day', alert_time) as day, count(*) 
            FROM alert_details 
            WHERE workshop = :workshop {date_filter}
            GROUP BY day ORDER BY day
        """)
        trend_df = pd.read_sql(trend_query, conn, params=params)
        
        # 3. Alerts by Type (using alert_parameter as type)
        type_query = text(f"""
            SELECT alert_parameter, count(*) 
            FROM alert_details 
            WHERE workshop = :workshop {date_filter}
            GROUP BY alert_parameter ORDER BY count(*) DESC
        """)
        type_df = pd.read_sql(type_query, conn, params=params)
        
        # 4. Alerts by Process Stage
        stage_query = text(f"""
            SELECT process_stage, count(*) 
            FROM alert_details 
            WHERE workshop = :workshop {date_filter}
            GROUP BY process_stage ORDER BY count(*) DESC
        """)
        stage_df = pd.read_sql(stage_query, conn, params=params)
        
        # 5. Top Responsible Persons
        person_query = text(f"""
            SELECT responsible_person, count(*) 
            FROM alert_details 
            WHERE workshop = :workshop {date_filter}
            GROUP BY responsible_person ORDER BY count(*) DESC LIMIT 10
        """)
        person_df = pd.read_sql(person_query, conn, params=params)

    return {
        "total": total_alerts,
        "trend": trend_df,
        "by_type": type_df,
        "by_stage": stage_df,
        "by_person": person_df
    }

def get_multi_workshop_stats(db_url, workshops, start_date, end_date):
    """
    Fetch aggregated statistics for multiple workshops for comparison.
    """
    engine = create_engine(db_url)
    
    # 1. Total Alerts per Workshop
    query_total = text("""
        SELECT workshop, COUNT(*) as total_count
        FROM alert_details
        WHERE workshop IN :workshops
          AND alert_time::date >= :start_date 
          AND alert_time::date <= :end_date
        GROUP BY workshop
        ORDER BY total_count DESC
    """)
    
    # 2. Daily Trends per Workshop
    query_trend = text("""
        SELECT alert_time::date as day, workshop, COUNT(*) as count
        FROM alert_details
        WHERE workshop IN :workshops
          AND alert_time::date >= :start_date 
          AND alert_time::date <= :end_date
        GROUP BY day, workshop
        ORDER BY day
    """)
    
    # 3. Top Causes (Parameter) per Workshop
    # We will fetch raw counts and process in python to get top 3 per workshop
    query_causes = text("""
        SELECT workshop, alert_parameter, COUNT(*) as count
        FROM alert_details
        WHERE workshop IN :workshops
          AND alert_time::date >= :start_date 
          AND alert_time::date <= :end_date
        GROUP BY workshop, alert_parameter
        ORDER BY workshop, count DESC
    """)
    
    with engine.connect() as conn:
        # Pass tuple for IN clause
        try:
             # handle tuple conversion explicitly for safer query
             workshops_tuple = tuple(workshops)
             
             total_df = pd.read_sql(query_total, conn, params={"workshops": workshops_tuple, "start_date": start_date, "end_date": end_date})
             trend_df = pd.read_sql(query_trend, conn, params={"workshops": workshops_tuple, "start_date": start_date, "end_date": end_date})
             causes_df = pd.read_sql(query_causes, conn, params={"workshops": workshops_tuple, "start_date": start_date, "end_date": end_date})
             
        except Exception:
             # Fallback if tuple issues (sometimes sqlalchemy/driver specific)
             # simpler to just read all filtered by date and filter in pandas if list is small, 
             # but let's try to stick to SQL.
             # If fail, returns empty
             return {"summary": pd.DataFrame(), "trends": pd.DataFrame(), "top_causes": pd.DataFrame()}
             
    return {
        "summary": total_df,
        "trends": trend_df,
        "top_causes": causes_df
    }

def get_weekly_stats(db_url, workshops, start_date, end_date):
    """
    Fetch weekly statistics for multiple workshops with Week-over-Week growth.
    """
    engine = create_engine(db_url)
    
    # query to get weekly counts
    # Using Postgres date_trunc('week', ...) 
    query = text("""
        SELECT 
            to_char(date_trunc('week', alert_time), 'MM.DD') || '-' || to_char(date_trunc('week', alert_time) + interval '6 days', 'MM.DD') as week_range,
            date_trunc('week', alert_time) as week_start,
            workshop,
            COUNT(*) as count
        FROM alert_details
        WHERE workshop IN :workshops
          AND alert_time::date >= :start_date 
          AND alert_time::date <= :end_date
        GROUP BY 1, 2, 3
        ORDER BY week_start, workshop
    """)
    
    # Calculate adjusted full-week dates in Python
    # This avoids complex SQL CTEs which might be failing with params
    import datetime
    
    def ensure_date(d):
        if isinstance(d, str):
             return datetime.datetime.strptime(d, '%Y-%m-%d').date()
        return d

    s = ensure_date(start_date)
    e = ensure_date(end_date)
    
    # Start of the week (Monday)
    adj_start = s - datetime.timedelta(days=s.weekday())
    
    # End of the week (Next Monday 00:00 for exclusive < comparison)
    # Sunday of end_date week is: e + (6 - e.weekday())
    # Next Monday is + 1 more day
    adj_end_excl = e + datetime.timedelta(days=(6 - e.weekday()) + 1)

    query = text("""
        SELECT 
            to_char(date_trunc('week', alert_time), 'MM.DD') || '-' || to_char(date_trunc('week', alert_time) + interval '6 days', 'MM.DD') as week_range,
            date_trunc('week', alert_time) as week_start,
            workshop,
            COUNT(*) as count
        FROM alert_details
        WHERE workshop IN :workshops
          AND alert_time >= :adj_start 
          AND alert_time < :adj_end
        GROUP BY 1, 2, 3
        ORDER BY week_start, workshop
    """)
    
    with engine.connect() as conn:
        try:
            workshops_tuple = tuple(workshops)
            df = pd.read_sql(query, conn, params={
                "workshops": workshops_tuple, 
                "adj_start": adj_start, 
                "adj_end": adj_end_excl
            })
        except Exception:
            return {"counts": pd.DataFrame(), "growth": pd.DataFrame()}
            
    if df.empty:
        return {"counts": pd.DataFrame(), "growth": pd.DataFrame()}

    # Pivot to get columns as Workshops
    pivot_df = df.pivot(index='week_range', columns='workshop', values='count').fillna(0)
    
    # Calculate Week-over-Week Growth (Ring Ratio)
    # pct_change gives (current - prev) / prev
    growth_df = pivot_df.pct_change()
    
    # Format growth as string "xx%"
    formatted_growth = growth_df.applymap(lambda x: f"{x:.2%}" if pd.notnull(x) else "-")
    
    return {
        "counts": pivot_df,
        "growth": formatted_growth,
        "long_df": df # Return the unpivoted dataframe for plotting
    }

def get_alert_causes(db_url, workshop, limit=50):
    """
    Fetch recent alert content and handling content for analysis.
    """
    engine = create_engine(db_url)
    query = text("""
        SELECT alert_content, handle_content, alert_parameter
        FROM alert_details 
        WHERE workshop = :workshop 
        ORDER BY alert_time DESC
        LIMIT :limit
    """)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params={"workshop": workshop, "limit": limit})
    return df

def get_weekly_parameter_stats(db_url, workshop, parameter, start_date, end_date):
    """
    Get weekly counts for a specific alert parameter.
    """
    engine = create_engine(db_url)
    
    # Using the same simplified weekly logic as get_weekly_stats
    import datetime
    def ensure_date(d):
        if isinstance(d, str):
             return datetime.datetime.strptime(d, '%Y-%m-%d').date()
        return d

    s = ensure_date(start_date)
    e = ensure_date(end_date)
    
    # Start of the week (Monday)
    adj_start = s - datetime.timedelta(days=s.weekday())
    
    # End of the week (Next Monday)
    adj_end_excl = e + datetime.timedelta(days=(6 - e.weekday()) + 1)
    
    query = text("""
        SELECT 
            to_char(date_trunc('week', alert_time), 'MM.DD') || '-' || to_char(date_trunc('week', alert_time) + interval '6 days', 'MM.DD') as week_range,
            date_trunc('week', alert_time) as week_start,
            COUNT(*) as count
        FROM alert_details
        WHERE workshop = :workshop
          AND alert_parameter = :parameter
          AND alert_time >= :adj_start 
          AND alert_time < :adj_end
        GROUP BY 1, 2
        ORDER BY week_start
    """)
    
    with engine.connect() as conn:
        try:
            df = pd.read_sql(query, conn, params={
                "workshop": workshop,
                "parameter": parameter,
                "adj_start": adj_start, 
                "adj_end": adj_end_excl
            })
        except Exception:
            return pd.DataFrame()
            
    return df

def get_parameter_daily_trends(db_url, workshop, start_date, end_date, limit=3):
    """
    Get daily trend for the top N alert parameters.
    Returns a dict {parameter_name: dataframe_of_daily_counts}
    """
    engine = create_engine(db_url)
    params = {
        "workshop": workshop, 
        "start_date": start_date, 
        "end_date": end_date,
        "limit": limit
    }
    
    # 1. Identify Top N Parameters
    top_query = text("""
        SELECT alert_parameter
        FROM alert_details
        WHERE workshop = :workshop
          AND alert_time >= :start_date
          AND alert_time <= :end_date
        GROUP BY alert_parameter
        ORDER BY count(*) DESC
        LIMIT :limit
    """)
    
    trend_data = {}
    
    with engine.connect() as conn:
        top_params = [row[0] for row in conn.execute(top_query, params)]
        
        # 2. For each, get daily trend
        for param in top_params:
            p_query = text("""
                SELECT date_trunc('day', alert_time) as day, count(*)
                FROM alert_details
                WHERE workshop = :workshop
                  AND alert_parameter = :param
                  AND alert_time >= :start_date
                  AND alert_time <= :end_date
                GROUP BY day
                ORDER BY day
            """)
            df = pd.read_sql(p_query, conn, params={**params, "param": param})
            trend_data[param] = df
            
    return trend_data

def delete_alerts(db_url, alert_ids):
    """
    Delete alerts by ID list.
    """
    if not alert_ids:
        return
        
    engine = create_engine(db_url)
    
    # alert_ids is a list of integers or strings
    # Using tuple for IN clause
    query = text("DELETE FROM alert_details WHERE id IN :ids")
    
    with engine.begin() as conn:
        conn.execute(query, params={"ids": tuple(alert_ids)})

def deduplicate_alerts_db(db_url):
    """
    Remove duplicate alerts based on workshop, alert_time, alert_content.
    Keep the one with the latest handle_time.
    Returns the number of deleted rows.
    """
    engine = create_engine(db_url)
    
    # PostgreSQL specific syntax using ctid and window function
    # Partition by logical ID (Workshop + Time + Content)
    # Order by handle_time DESC (Keep latest)
    sql = """
    DELETE FROM alert_details a
    USING (
        SELECT ctid,
               ROW_NUMBER() OVER (
                   PARTITION BY workshop, alert_time, alert_content
                   ORDER BY handle_time DESC NULLS LAST
               ) as rn
        FROM alert_details
    ) t
    WHERE a.ctid = t.ctid AND t.rn > 1
    """
    
    try:
        with engine.begin() as conn:
            result = conn.execute(text(sql))
            return result.rowcount
    except Exception as e:
        print(f"Error during deduplication: {e}")
        return -1

def clear_all_alerts(db_url):
    """
    Delete ALL records from alert_details.
    Returns the number of deleted rows.
    """
    engine = create_engine(db_url)
    sql = text("DELETE FROM alert_details")
    
    try:
        with engine.begin() as conn:
            result = conn.execute(sql)
            return result.rowcount
    except Exception as e:
        print(f"Error clearing data: {e}")
        return -1

# --- Pit Inspection Management ---

def get_pit_data(db_url, workshop=None, team=None, pit_no=None, type_val=None, layer=None, start_date=None, end_date=None, limit=10000, offset=0):
    """
    Fetch filtered Pit Inspection data.
    """
    engine = create_engine(db_url)
    
    query_str = "SELECT * FROM pit_inspection WHERE 1=1"
    params = {}
    
    if workshop and workshop != "全部":
        if isinstance(workshop, (list, tuple)):
            if len(workshop) > 0:
                query_str += " AND workshop IN :workshop"
                params['workshop'] = tuple(workshop)
        else:
            query_str += " AND workshop = :workshop"
            params['workshop'] = workshop
    
    if team and team != "全部":
        query_str += " AND team = :team"
        params['team'] = team
        
    if pit_no and pit_no != "全部":
        query_str += " AND pit_no = :pit_no"
        params['pit_no'] = pit_no
        
    if type_val and type_val != "全部":
        query_str += " AND type = :type"
        params['type'] = type_val
        
    if layer and layer != "全部":
        query_str += " AND layer = :layer"
        params['layer'] = layer
        
    if start_date:
        query_str += " AND inspect_date >= :start_date"
        params['start_date'] = start_date
        
    if end_date:
        query_str += " AND inspect_date <= :end_date"
        params['end_date'] = end_date
        
    query_str += " ORDER BY inspect_date DESC"
    
    if limit is not None:
        query_str += " LIMIT :limit"
        params['limit'] = limit
    
    if offset > 0:
        query_str += " OFFSET :offset"
        params['offset'] = offset
    
    try:
        df = pd.read_sql(text(query_str), engine, params=params)
        return df
    except Exception as e:
        print(f"Error fetching pit data: {e}")
        return pd.DataFrame()

def get_pit_data_count(db_url, workshop=None, team=None, pit_no=None, type_val=None, layer=None, start_date=None, end_date=None):
    """
    Get total count of Pit Inspection data matching filters.
    """
    engine = create_engine(db_url)
    
    query_str = "SELECT COUNT(*) FROM pit_inspection WHERE 1=1"
    params = {}
    
    if workshop and workshop != "全部":
        if isinstance(workshop, (list, tuple)):
            if len(workshop) > 0:
                query_str += " AND workshop IN :workshop"
                params['workshop'] = tuple(workshop)
        else:
            query_str += " AND workshop = :workshop"
            params['workshop'] = workshop
    
    if team and team != "全部":
        query_str += " AND team = :team"
        params['team'] = team
        
    if pit_no and pit_no != "全部":
        query_str += " AND pit_no = :pit_no"
        params['pit_no'] = pit_no
        
    if type_val and type_val != "全部":
        query_str += " AND type = :type"
        params['type'] = type_val
        
    if layer and layer != "全部":
        query_str += " AND layer = :layer"
        params['layer'] = layer
        
    if start_date:
        query_str += " AND inspect_date >= :start_date"
        params['start_date'] = start_date
        
    if end_date:
        query_str += " AND inspect_date <= :end_date"
        params['end_date'] = end_date
        
    try:
        with engine.connect() as conn:
            return conn.execute(text(query_str), params).scalar()
    except Exception as e:
        print(f"Error fetching pit data count: {e}")
        return 0

def update_pit_data(db_url, row_id, data_dict):
    """
    Update a single pit inspection record by ID.
    data_dict contains {column: new_value}.
    """
    engine = create_engine(db_url)
    
    # Construct SET clause dynamically
    set_clause = ", ".join([f"{k} = :{k}" for k in data_dict.keys()])
    sql = text(f"UPDATE pit_inspection SET {set_clause} WHERE id = :id")
    
    params = data_dict.copy()
    params['id'] = int(row_id)
    
    try:
        with engine.begin() as conn:
            result = conn.execute(sql, params=params)
            return result.rowcount
    except Exception as e:
        print(f"Error updating pit data: {e}")
        return -1

def delete_pit_data(db_url, ids):
    """
    Delete pit inspection records by list of IDs.
    """
    if not ids:
        return 0
        
    engine = create_engine(db_url)
    sql = text("DELETE FROM pit_inspection WHERE id IN :ids")
    
    try:
        with engine.begin() as conn:
            conn.execute(sql, params={"ids": tuple(ids)})
            return len(ids)
    except Exception as e:
        print(f"Error deleting pit data: {e}")
        return -1

def get_unique_pit_values(db_url, column):
    """Get unique values for filters"""
    engine = create_engine(db_url)
    try:
        query = text(f"SELECT DISTINCT {column} FROM pit_inspection ORDER BY {column}")
        with engine.connect() as conn:
             result = conn.execute(query)
             return [row[0] for row in result if row[0] is not None]
    except:
        return []

# --- Quality / Tasting Inspection Management ---

def get_quality_data(db_url, workshop=None, rank=None, sample_id=None, start_date=None, end_date=None, limit=5000):
    """
    Fetch filtered Quality Inspection data.
    """
    engine = create_engine(db_url)
    
    query_str = "SELECT * FROM quality_inspection WHERE 1=1"
    params = {}
    
    if workshop and workshop != "全部":
        if isinstance(workshop, (list, tuple)):
             if len(workshop) > 0 and "全部" not in workshop:
                query_str += " AND workshop IN :workshop"
                params['workshop'] = tuple(workshop)
        else:
            query_str += " AND workshop = :workshop"
            params['workshop'] = workshop
        
    if rank and rank != "全部":
        if isinstance(rank, (list, tuple)):
            if len(rank) > 0 and "全部" not in rank:
                query_str += " AND rank IN :rank"
                params['rank'] = tuple(rank)
        else:
            query_str += " AND rank = :rank"
            params['rank'] = rank
        
    if sample_id:
        query_str += " AND sample_id ILIKE :sample_id"
        params['sample_id'] = f"%{sample_id}%"
        
    if start_date:
        query_str += " AND inspect_date >= :start_date"
        params['start_date'] = start_date
        
    if end_date:
        query_str += " AND inspect_date <= :end_date"
        params['end_date'] = end_date
        
    query_str += " ORDER BY inspect_date DESC NULLS LAST, created_at DESC LIMIT :limit"
    params['limit'] = limit
    
    try:
        df = pd.read_sql(text(query_str), engine, params=params)
        return df
    except Exception as e:
        print(f"Error fetching quality data: {e}")
        return pd.DataFrame()

def delete_quality_data(db_url, ids):
    """
    Delete quality inspection records by list of IDs.
    """
    if not ids:
        return 0
        
    engine = create_engine(db_url)
    sql = text("DELETE FROM quality_inspection WHERE id IN :ids")
    
    try:
        with engine.begin() as conn:
            conn.execute(sql, params={"ids": tuple(ids)})
            return len(ids)
    except Exception as e:
        print(f"Error deleting quality data: {e}")
        return -1

def delete_zero_quality_data(db_url):
    """
    Delete records where ALL chemical indicators are 0 or NULL.
    """
    engine = create_engine(db_url)
    # Check all 11 indicators
    cols = [
        'methanol', 'ethyl_acetate', 'n_propanol', 'sec_butanol', 'isobutanol',
        'n_butanol', 'ethyl_butyrate', 'isoamyl_alcohol', 'ethyl_lactate',
        'ethyl_hexanoate', 'cyclamate'
    ]
    # Condition: All are 0 or NULL
    conditions = [f"({c} IS NULL OR {c} = 0)" for c in cols]
    where_clause = " AND ".join(conditions)
    
    sql = text(f"DELETE FROM quality_inspection WHERE {where_clause}")
    
    try:
        with engine.begin() as conn:
            result = conn.execute(sql)
            return result.rowcount
    except Exception as e:
        print(f"Error deleting zero data: {e}")
        return -1

def get_unique_quality_values(db_url, column):
    """Get unique values for quality filters"""
    engine = create_engine(db_url)
    try:
        query = text(f"SELECT DISTINCT {column} FROM quality_inspection ORDER BY {column}")
        with engine.connect() as conn:
             result = conn.execute(query)
             return [row[0] for row in result if row[0] is not None]
    except:
        return []

def get_all_quality_comments(db_url):
    """
    Fetch all non-null comments from quality_inspection table.
    """
    engine = create_engine(db_url)
    try:
        query = text("SELECT comments FROM quality_inspection WHERE comments IS NOT NULL AND comments != ''")
        with engine.connect() as conn:
             result = conn.execute(query)
             return [row[0] for row in result]
    except Exception as e:
        print(f"Error fetching comments: {e}")
        return []

def get_sorted_workshops(db_url):
    """Fetch workshops sorted by custom display_order"""
    engine = create_engine(db_url)
    try:
        # Priority: explicit order. If not in sorting table, show at end.
        query = text("""
            SELECT workshop_name 
            FROM workshop_sorting 
            ORDER BY display_order ASC
        """)
        with engine.connect() as conn:
             result = conn.execute(query)
             rows = [row[0] for row in result]
             
        # Fallback: if sorting table empty (unlikely), return empty to trigger fallback
        return rows
    except Exception as e:
        print(f"Error fetching sorted workshops: {e}")
        return []
