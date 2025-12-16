import streamlit as st

st.set_page_config(
    page_title="酿酒数据分析系统",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("酿酒作为数据分析系统")

st.sidebar.title("导航")
selection = st.sidebar.radio("前往", ["仪表盘", "数据分析", "上传数据", "设置"], index=1)

if selection == "仪表盘":
    st.write("## 仪表盘")
    st.info("欢迎使用酿酒数据分析系统。请从侧边栏选择一个模块。")

elif selection == "上传数据":
    import os
    from src.data.loader import load_alert_details_from_excel
    
    st.write("## 数据上传中心")
    
    upload_type = st.selectbox(
        "选择数据类型",
        ["报警数据", "窖池检验数据", "质量检验数据(品评)", "馏酒数据", "甑锅生产数据", "车间排次时间设定"]
    )
    st.subheader(f"上传{upload_type}")
    uploaded_file = st.file_uploader("只支持 Excel 文件 (.xlsx)", type=['xlsx'], key="main_uploader")
    
    if uploaded_file and st.button("处理并加载到数据库", key="btn_main_load"):
        save_path = os.path.join("data/raw", uploaded_file.name)
        # Ensure dir exists
        os.makedirs("data/raw", exist_ok=True)
        
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success(f"文件已保存至 {save_path}")
        
        try:
            db_url = "postgresql://admin:password@localhost:5433/winery_db"
            
            with st.spinner("正在处理数据..."):
                if upload_type == "报警数据":
                    count = load_alert_details_from_excel(save_path, db_url)
                    st.success(f"成功加载 {count} 条报警记录！")
                    
                elif upload_type == "窖池检验数据":
                    from src.data.ingest_pit_data import load_pit_inspection_from_excel
                    count = load_pit_inspection_from_excel(save_path, db_url)
                    st.success(f"成功加载 {count} 条窖池检验记录 (宽表模式)！")
                    
                elif upload_type == "质量检验数据(品评)":
                    from src.data.ingest_quality_data import load_quality_from_excel
                    count = load_quality_from_excel(save_path, db_url)
                    st.success(f"成功加载 {count} 条品评/质量检验记录！")
                    
                elif upload_type == "馏酒数据":
                    from src.data.ingest_distillation import load_distillation_data_from_excel
                    count = load_distillation_data_from_excel(save_path, db_url)
                    st.success(f"成功加载 {count} 条馏酒记录！")
                    
                elif upload_type == "甑锅生产数据":
                    from src.data.ingest_pot_production import load_pot_production_from_excel
                    success, message, count = load_pot_production_from_excel(db_url, uploaded_file)
                    if success:
                        st.success(f"{message} - 共 {count} 条记录")
                    else:
                        st.error(message)
                elif upload_type == "车间排次时间设定":
                    from src.data.ingest_workshop_schedule import load_workshop_schedule_from_excel
                    success, message, count = load_workshop_schedule_from_excel(db_url, uploaded_file)
                    if success:
                        st.success(f"{message} - 共 {count} 条记录")
                    else:
                        st.error(message)
                    
        except Exception as e:
            st.error(f"处理失败: {e}")

elif selection == "数据分析":
    st.sidebar.markdown("---")
    
    # Initialize Specs Table (Ensure exists)
    try:
        from src.data.specs import init_specs_table
        db_url = "postgresql://admin:password@localhost:5433/winery_db" # Ensure scope or redefine
        init_specs_table(db_url)
    except Exception as e:
        print(f"Init specs failed: {e}")

    analysis_type = st.sidebar.radio("分析类型", ["报警详情分析", "车间报警画像", "多车间对比分析", "多车间报警统计分析", "车间综合对比", "窖池入池分析", "窖池出池分析", "质量数据分析", "馏酒数据分析", "甑锅生产数据分析", "甑锅生产数据查询", "窖池数据管理", "质量数据管理", "检验标准管理", "敬请期待..."], index=9)
    
    db_url = "postgresql://admin:password@localhost:5433/winery_db"
    
    if analysis_type == "报警详情分析":
        from src.data.query import get_alert_details, get_unique_values
        import datetime
        
        st.write("## 报警详情分析")
        
        # DB URL
        db_url = "postgresql://admin:password@localhost:5433/winery_db"
        
        # Filters in Sidebar (or Expandable)
        st.sidebar.markdown("### 筛选条件")
        
        # Fetch unique values for dropdowns
        try:
            workshops = ["全部"] + get_unique_values(db_url, "workshop")
            levels = ["全部"] + get_unique_values(db_url, "alert_level")
            stages = ["全部"] + get_unique_values(db_url, "process_stage")
        except Exception as e:
            st.error(f"数据库错误: {e}")
            workshops, levels, stages = ["全部"], ["全部"], ["全部"]
        
        selected_workshop = st.sidebar.selectbox("车间", workshops)
        selected_level = st.sidebar.selectbox("报警级别", levels)
        selected_stage = st.sidebar.selectbox("工艺阶段", stages)
        
        # Date Range
        today = datetime.date.today()
        start_date = st.sidebar.date_input("开始日期", today - datetime.timedelta(days=30))
        end_date = st.sidebar.date_input("结束日期", today)
        
        if start_date > end_date:
            st.error("错误: 结束日期必须在开始日期之后。")
        else:
            # Load filtered data
            try:
                # Map "All" back to None or handle in query? 
                # Assuming query handles None if filters are optional, 
                # but need to check if 'All' string is passed.
                # Assuming get_alert_details logic handles "All" or we need to pass None.
                # Let's verify get_alert_details first or assume standard logic.
                # Since I am only doing translation, I will map "全部" back to None if needed, 
                # but checking the previous code it passed "All".
                # If backend expects "All", I should map "全部" -> "All" before calling.
                
                w_param = "All" if selected_workshop == "全部" else selected_workshop
                l_param = "All" if selected_level == "全部" else selected_level
                s_param = "All" if selected_stage == "全部" else selected_stage

                df = get_alert_details(
                    db_url, 
                    workshop=w_param, 
                    alert_level=l_param, 
                    process_stage=s_param,
                    start_date=start_date,
                    end_date=end_date
                )
                
                # Deduplication Button
                col_title, col_btn = st.columns([4, 1])
                with col_title:
                    st.write(f"**找到 {len(df)} 条记录。**")
                with col_btn:
                    if st.button("🗑️ 报警去重", help="保留处理时间最晚的记录，删除其他重复项"):
                         from src.data.query import deduplicate_alerts_db
                         with st.spinner("正在执行去重操作..."):
                             del_count = deduplicate_alerts_db(db_url)
                         if del_count >= 0:
                             st.success(f"去重完成，已删除 {del_count} 条重复数据。")
                             st.rerun()
                         else:
                             st.error("去重操作失败，详情请查看后台日志。")
                
                # Clear All Data (Safe Delete)
                with st.expander("🗑️ 数据管理 (清空数据)", expanded=False):
                    st.warning("⚠️ 警告：此操作将永久删除数据库中【所有】报警详情记录，不可恢复！")
                    col_chk, col_del = st.columns([3, 1])
                    with col_chk:
                        confirm_clear = st.checkbox("我已知晓风险，确认清空所有数据", key="chk_clear_all")
                    with col_del:
                        if st.button("☣️ 清空所有数据", type="primary", disabled=not confirm_clear, key="btn_clear_all"):
                            from src.data.query import clear_all_alerts
                            with st.spinner("正在清空数据库..."):
                                clear_count = clear_all_alerts(db_url)
                            if clear_count >= 0:
                                st.success(f"操作成功！已清空 {clear_count} 条记录。")
                                st.rerun()
                            else:
                                st.error("清空操作失败。")

                st.dataframe(df, use_container_width=True, height=800)
                
            except Exception as e:
                st.error(f"加载数据出错: {e}")

        try:
            workshops = get_unique_values(db_url, "workshop")
        except:
            workshops = []
            
    elif analysis_type == "窖池数据管理":
        from src.data.query import get_pit_data, update_pit_data, delete_pit_data, get_unique_pit_values, get_pit_data_count
        import datetime
        import math
        
        st.write("## 窖池数据管理 (查询/编辑/删除)")
        
        db_url = "postgresql://admin:password@localhost:5433/winery_db"
        
        # --- Filters ---
        st.sidebar.markdown("### 筛选条件")
        try:
            workshops = ["全部"] + get_unique_pit_values(db_url, "workshop")
            teams = ["全部"] + get_unique_pit_values(db_url, "team")
            types = ["全部"] + get_unique_pit_values(db_url, "type")
        except:
            workshops, teams, types = ["全部"], ["全部"], ["全部"]
            
        sel_ws = st.sidebar.selectbox("车间", workshops, key="pm_ws")
        sel_team = st.sidebar.selectbox("班组", teams, key="pm_team")
        sel_type = st.sidebar.selectbox("类型", types, key="pm_type")
        
        search_pit = st.sidebar.text_input("搜索窖号 (模糊)", key="pm_pit")
        
        today = datetime.date.today()
        # Default show recent 30 days info for management to avoid overload
        start_date = st.sidebar.date_input("开始日期", today - datetime.timedelta(days=30), key="pm_start")
        end_date = st.sidebar.date_input("结束日期", today, key="pm_end")
        
        # Pagination Settings
        PAGE_SIZE = 1000
        
        # Query
        if st.sidebar.button("查询", key="pm_query"):
            st.session_state['pm_run_query'] = True
            st.session_state['pm_page'] = 1 # Reset to page 1 on new query
            
        if st.session_state.get('pm_run_query', True): # Run by default on load or after query
            # Filter logic
            pit_val = search_pit if search_pit else None
            
            # 1. Get Total Count
            with st.spinner("正在查询总数..."):
                total_count = get_pit_data_count(
                    db_url,
                    workshop=sel_ws,
                    team=sel_team,
                    type_val=sel_type,
                    pit_no=pit_val,
                    start_date=start_date,
                    end_date=end_date
                )
            
            if total_count == 0:
                 st.info("未找到符合条件的记录。")
            else:
                total_pages = math.ceil(total_count / PAGE_SIZE)
                
                # Check page in session
                current_page = st.session_state.get('pm_page', 1)
                if current_page > total_pages: current_page = total_pages
                if current_page < 1: current_page = 1
                
                # Pagination Controls
                c_pg1, c_pg2 = st.columns([2, 2])
                with c_pg1:
                    st.write(f"共找到 **{total_count}** 条记录，共 **{total_pages}** 页")
                with c_pg2:
                    if total_pages > 1:
                        st.session_state['pm_page'] = st.number_input(
                            "页码", 
                            min_value=1, 
                            max_value=total_pages, 
                            value=current_page, 
                            step=1,
                            key="pm_page_input"
                        )
                    else:
                        st.session_state['pm_page'] = 1
                
                # Update current_page from input
                current_page = st.session_state['pm_page']
                offset = (current_page - 1) * PAGE_SIZE
                
                # 2. Get Paginated Data
                df = get_pit_data(
                    db_url,
                    workshop=sel_ws,
                    team=sel_team,
                    type_val=sel_type,
                    pit_no=pit_val, 
                    start_date=start_date,
                    end_date=end_date,
                    limit=PAGE_SIZE,
                    offset=offset
                )
                
                st.caption(f"当前显示第 {offset+1} - {min(offset+len(df), total_count)} 条记录")
                
                # Formatting for display/edit
            
            # Formatting for display/edit
            # Translate columns
            col_map = {
                "workshop": "车间",
                "team": "班组",
                "pit_no": "窖号",
                "layer": "层次",
                "type": "类型",
                "total_acidity": "酸度",
                "starch": "淀粉",
                "moisture": "水分",
                "sugar": "糖分",
                "alcohol": "酒精度",
                "inspect_date": "检验日期",
                "created_at": "录入时间"
            }
            # We want to edit 'id' to delete? No, id is hidden usually.
            
            # Editable Dataframe
            # We can use st.data_editor to allow quick edits?
            # Supporting full CRUD is complex visually.
            # Let's do similar to Alert Management: Selection -> Delete.
            
            # Rename for display
            df_display = df.rename(columns=col_map)
            
            # Configure columns
            column_config = {
                "检验日期": st.column_config.DateColumn("检验日期", format="YYYY-MM-DD"),
                "录入时间": st.column_config.DatetimeColumn("录入时间", format="YYYY-MM-DD HH:mm"),
                "酸度": st.column_config.NumberColumn("酸度", format="%.2f"),
                "淀粉": st.column_config.NumberColumn("淀粉", format="%.1f%%"),
                "水分": st.column_config.NumberColumn("水分", format="%.1f%%"),
            }
            
            event = st.dataframe(
                df_display,
                use_container_width=True,
                hide_index=True,
                column_config=column_config,
                on_select="rerun",
                selection_mode="multi-row"
            )
            
            selected_rows = event.selection.get("rows")
            
            if selected_rows:
                st.divider()
                st.error(f"已选择 {len(selected_rows)} 条记录")
                
                if st.button("🗑️ 删除选中记录", type="primary", key="btn_pit_del"):
                    # Map back to IDs
                    # We need the original IDs. df and df_display have same index order if not sorted by user in UI?
                    # Streamlit df sorting in UI doesn't affect the returned selection index usually (it's 0-based index of provided df).
                    # So we can use df.iloc[selected_rows].
                    ids_to_del = df.iloc[selected_rows]['id'].tolist()
                    
                    if ids_to_del:
                        with st.spinner("正在删除..."):
                            res = delete_pit_data(db_url, ids_to_del)
                        if res >= 0:
                            st.success(f"成功删除 {res} 条记录")
                            st.rerun()
                        else:
                            st.error("删除失败")
    elif analysis_type == "车间综合对比":
        st.title("🏭 车间综合对比")
        st.info("在一个页面对比多个车间的：报警信息、窖池入池、出池及质量检验全链路数据。")
        
        import re

        def parse_alert_content_values(content):
            """
            Extract Measured and Standard values from alert content.
            Format: "当前值19.2min(范围：≥30min)"
            Returns: (Measured, Standard)
            """
            if not isinstance(content, str):
                return None, None
            
            # Regex handles:
            # "当前值" prefix
            # Group 1: Value (lazy match until paren)
            # Paren (English or Chinese)
            # "范围" and Colon (English or Chinese)
            # Group 2: Standard (lazy match until closing paren)
            # Closing Paren
            pattern = r"当前值(.*?)[(（]范围[:：](.*?)[)）]"
            match = re.search(pattern, content)
            if match:
                val = match.group(1).strip()
                std = match.group(2).strip()
                
                # Format: Insert space between Number and Unit if needed (e.g. 19.2min -> 19.2 min)
                val = re.sub(r'(\d)([a-zA-Z])', r'\1 \2', val)
                
                return val, std
            return None, None

        from src.utils.workshop_utils import get_sorted_workshops
        from src.data.query import get_alert_details
        import datetime
        import pandas as pd
        import numpy as np
        
        # --- Filters ---
        st.sidebar.markdown("### 筛选条件")
        
        # 1. Date Range
        today = datetime.date.today()
        start_date = st.sidebar.date_input("开始日期", datetime.date(2025, 9, 1))
        end_date = st.sidebar.date_input("结束日期", datetime.date(2025, 12, 14))
        
        # 2. Workshops (Sorted)
        try:
            workshops = get_sorted_workshops(db_url)
        except Exception:
            workshops = []
        
        if not workshops:
            st.error("无法获取车间列表。")
        else:
            # Multi-select for workshops
            target_defaults = ["三车间", "四车间", "五车间", "六车间"]
            default_ws = [w for w in target_defaults if w in workshops]
            if not default_ws:
                 default_ws = workshops[:2] if len(workshops) >= 2 else workshops
            
            selected_workshops = st.sidebar.multiselect("选择车间 (可多选)", workshops, default=default_ws)
            
            if not selected_workshops:
                st.warning("请至少选择一个车间进行分析。")
            else:
                st.subheader(f"当前对比对象: {', '.join(selected_workshops)}")
                
                # 1. Alarm Info
                st.markdown("### 1️⃣ 报警信息综合对比")
                with st.expander("查看报警对比详情 (3天周期报警量)", expanded=True):
                    # Fetch Data
                    with st.spinner("正在加载报警数据..."):
                        # Ensure get_alert_details supports "All" or similar logic. 
                        # Assuming "All" works based on previous code usage
                        df_alerts = get_alert_details(
                            db_url, 
                            workshop="All", 
                            start_date=start_date, 
                            end_date=end_date
                        )
                    
                    if not df_alerts.empty:
                        # Filter Selected
                        mask = df_alerts['workshop'].isin(selected_workshops)
                        filtered_alerts = df_alerts[mask].copy()
                        
                        if not filtered_alerts.empty:
                            filtered_alerts['date'] = pd.to_datetime(filtered_alerts['alert_time'])
                            
                            # Group by Workshop & 3D
                            grouped = filtered_alerts.groupby(['workshop', pd.Grouper(key='date', freq='3D')]).size().reset_index(name='count')
                            
                            # Pivot (Index=Date, Col=Workshop)
                            pivot_df = grouped.pivot(index='date', columns='workshop', values='count').fillna(0).astype(int)
                            
                            # Sort Columns
                            final_cols = [w for w in selected_workshops if w in pivot_df.columns]
                            pivot_df = pivot_df[final_cols]
                            
                            # --- Chart Data (Numeric, for Plot) ---
                            chart_df = pivot_df.copy()
                            chart_df.index = chart_df.index.strftime('%Y-%m-%d')
                            
                            # --- Table Data (With Growth & Totals) ---
                            table_df = pivot_df.copy()
                            # 1. Row Total
                            table_df['合计'] = table_df.sum(axis=1)
                            
                            # 2. Calculate Growth
                            # Use float for growth calc
                            growth_vals = table_df.pct_change() * 100
                            
                            # 3. Interleave Columns
                            combined_df = pd.DataFrame(index=table_df.index)
                            
                            for col in table_df.columns:
                                combined_df[col] = table_df[col]
                                growth_col = f"{col} 环比"
                                # Format: +10%, -5%
                                combined_df[growth_col] = growth_vals[col].fillna(0).apply(lambda x: f"{x:+.0f}%" if pd.notnull(x) and x !=0 and abs(x)!=np.inf else "-")
                                # Fix first row manually to "-" later or accept fills. 
                                # pct_change([0, 10]) -> inf. Handle inf?
                                # If prev is 0, growth is inf. Display as "+∞" or "-"?
                                # Let's show "New" or just "-". Standard is "-" for divide by zero usually in summary.
                            
                            # Handle First Row Growth explicitly (always -)
                            # And Handle Divide by Zero (infs)
                            # Actually iterating is cleaner for formatted strings
                            
                            # Let's fix combined_df growth columns
                            for col in table_df.columns:
                                growth_col = f"{col} 环比"
                                # Re-apply logic tailored to rows
                                # Explicit loop for safety with Inf/NaN
                                new_col_vals = []
                                series = table_df[col]
                                for i in range(len(series)):
                                    if i == 0:
                                        new_col_vals.append("-")
                                    else:
                                        prev = series.iloc[i-1]
                                        curr = series.iloc[i]
                                        if prev == 0:
                                            val = "New" if curr > 0 else "-"
                                        else:
                                            pct = (curr - prev) / prev * 100
                                            val = f"{pct:+.0f}%"
                                        new_col_vals.append(val)
                                combined_df[growth_col] = new_col_vals

                            # 4. Column Totals (Bottom Row)
                            sum_row = table_df.sum()
                            combined_df.index = combined_df.index.strftime('%Y-%m-%d')
                            
                            total_row_data = {}
                            for col in table_df.columns:
                                total_row_data[col] = int(sum_row[col])
                                total_row_data[f"{col} 环比"] = "-"
                            
                            total_row_df = pd.DataFrame([total_row_data], index=["总计"])
                            final_display_df = pd.concat([combined_df, total_row_df])

                            st.subheader("📊 各车间分时段报警统计表")
                            
                            event_trend = st.dataframe(
                                final_display_df, 
                                use_container_width=True,
                                on_select="rerun",
                                selection_mode="single-cell"
                            )
                            st.caption("ℹ️ 统计口径: 每3天为一个统计周期。点击表格数字可查看该时段详细报警记录。")
                            
                            # Handle Selection
                            sel_ws_trend = None
                            sel_date_str = None
                            
                            if event_trend and event_trend.selection:
                                if hasattr(event_trend.selection, "cells") and len(event_trend.selection.cells) > 0:
                                    cell = event_trend.selection.cells[0]
                                    r_idx = cell[0]
                                    col_name = cell[1]
                                    
                                    if 0 <= r_idx < len(final_display_df):
                                        sel_date_str = final_display_df.index[r_idx]
                                        # Clean column name (remove " 环比")
                                        sel_ws_trend = col_name.replace(" 环比", "").strip()
                                        
                                        if sel_date_str == "总计" or sel_ws_trend == "合计" or sel_ws_trend == "总计":
                                            sel_ws_trend = None
                            
                            if sel_ws_trend and sel_date_str:
                                try:
                                    start_dt = pd.to_datetime(sel_date_str)
                                    end_dt = start_dt + pd.Timedelta(days=3)
                                    
                                    st.markdown(f"#### 🔎 周期详情: {sel_ws_trend} ({start_dt.strftime('%m-%d')} 至 {(end_dt - pd.Timedelta(days=1)).strftime('%m-%d')})")
                                    
                                    mask_trend = (
                                        (filtered_alerts['workshop'] == sel_ws_trend) & 
                                        (pd.to_datetime(filtered_alerts['alert_time']) >= start_dt) & 
                                        (pd.to_datetime(filtered_alerts['alert_time']) < end_dt)
                                    )
                                    trend_detail_df = filtered_alerts[mask_trend].copy()
                                    
                                    if not trend_detail_df.empty:
                                        # Apply value extraction
                                        extracted = trend_detail_df['alert_content'].apply(parse_alert_content_values)
                                        trend_detail_df['measured_val'] = [x[0] if x else None for x in extracted]
                                        trend_detail_df['standard_val'] = [x[1] if x else None for x in extracted]

                                        display_cols = ['workshop', 'alert_time', 'alert_parameter', 'alert_content', 'measured_val', 'standard_val', 'handled_by', 'handle_content']
                                        # Ensure columns exist
                                        final_cols = [c for c in display_cols if c in trend_detail_df.columns]
                                        display_df = trend_detail_df[final_cols].copy()
                                        
                                        rename_map = {
                                            'workshop': '车间号', 
                                            'alert_time': '报警日期', 
                                            'alert_parameter': '报警类别',
                                            'alert_content': '报警信息', 
                                            'measured_val': '采集值',
                                            'standard_val': '标准值',
                                            'handled_by': '处理人', 
                                            'handle_content': '处理内容'
                                        }
                                        display_df = display_df.rename(columns=rename_map)
                                        
                                        # Format Date for Table
                                        if '报警日期' in display_df.columns:
                                            display_df['报警日期'] = pd.to_datetime(display_df['报警日期']).dt.strftime('%m-%d %H:%M')
                                        st.table(display_df.sort_values('报警日期', ascending=False).fillna(""))
                                    else:
                                        st.info("该时段无详细报警记录 (可能是历史数据清洗原因)。")
                                except Exception:
                                    pass # Ignore parsing errors for non-date rows if any
                            
                            st.subheader("📈 报警趋势对比图")
                            
                            import plotly.express as px
                            
                            # Calculate global Max Y for consistent scaling across charts
                            max_val = chart_df.max().max() if not chart_df.empty else 0
                            y_upper = max_val * 1.1 if max_val > 0 else 10
                            
                            # Display separate chart for each workshop (Grid Layout: 2 per row)
                            for i in range(0, len(selected_workshops), 2):
                                cols = st.columns(2)
                                batch_ws = selected_workshops[i:i+2]
                                
                                for j, ws in enumerate(batch_ws):
                                    with cols[j]:
                                        if ws in chart_df.columns:
                                            # Prepare data
                                            ws_data = chart_df[[ws]].reset_index()
                                            ws_data.columns = ['date', 'count']
                                            
                                            fig = px.bar(
                                                ws_data,
                                                x='date',
                                                y='count',
                                                title=f"📊 {ws}",
                                                labels={'count': '报警次数', 'date': '统计周期'},
                                                height=300,
                                                text='count'
                                            )
                                            
                                            # Configure Layout with shared Y-axis range
                                            fig.update_layout(
                                                yaxis_range=[0, y_upper],
                                                yaxis_title="报警次数",
                                                xaxis_title=None,
                                                margin=dict(l=20, r=20, t=30, b=20)
                                            )
                                            fig.update_traces(textposition='outside')
                                            
                                            st.plotly_chart(fig, use_container_width=True, key=f"trend_{ws}")
                            
                            st.divider()
                            st.subheader("📊 各车间预警参数类别分析")
                            
                            if 'alert_parameter' in filtered_alerts.columns:
                                # Group by Workshop & Parameter
                                param_grouped = filtered_alerts.groupby(['workshop', 'alert_parameter']).size().reset_index(name='count')
                                
                                # Create Stacked Bar Chart
                                # X = Workshop, Y = Count, Color = Parameter
                                fig_param = px.bar(
                                    param_grouped,
                                    x='workshop',
                                    y='count',
                                    color='alert_parameter',
                                    title="各车间预警参数分布 (堆叠图)",
                                    labels={'workshop': '车间', 'count': '报警次数', 'alert_parameter': '预警参数'},
                                    text='count'
                                )
                                fig_param.update_layout(xaxis_title="车间", yaxis_title="报警次数", barmode='stack')
                                fig_param.update_traces(textposition='inside', insidetextanchor='middle')
                                
                                st.plotly_chart(fig_param, use_container_width=True, key="param_dist")
                                
                                st.markdown("#### 📄 参数分布详细数据")
                                # Pivot for readable table
                                pivot_param = param_grouped.pivot(index='alert_parameter', columns='workshop', values='count').fillna(0).astype(int)
                                # Sort columns
                                final_cols_param = [w for w in selected_workshops if w in pivot_param.columns]
                                pivot_param = pivot_param[final_cols_param]
                                
                                # Add Total
                                pivot_param['合计'] = pivot_param.sum(axis=1)
                                # Add Total Row
                                sum_row = pivot_param.sum()
                                pivot_param.loc['总计'] = sum_row
                                
                                event = st.dataframe(
                                    pivot_param, 
                                    use_container_width=True,
                                    on_select="rerun",
                                    selection_mode="single-cell"
                                )
                                
                                selected_param = None
                                selected_ws_col = None
                                
                                if event and event.selection:
                                    # Handle 'cells' (from single-cell mode)
                                    if hasattr(event.selection, "cells") and len(event.selection.cells) > 0:
                                        cell = event.selection.cells[0]
                                        row_idx = cell[0]
                                        selected_ws_col = cell[1] # Column name
                                        if 0 <= row_idx < len(pivot_param):
                                            selected_param = pivot_param.index[row_idx]
                                    
                                    # Handle 'rows'/'columns' (legacy or other modes)
                                    elif len(event.selection.rows) > 0 and len(event.selection.columns) > 0:
                                        row_idx = event.selection.rows[0]
                                        col_idx = event.selection.columns[0]
                                        selected_param = pivot_param.index[row_idx]
                                        selected_ws_col = pivot_param.columns[col_idx]

                                if selected_param and selected_ws_col:
                                    
                                    # Handle Total/Sum columns/rows gracefully
                                    if selected_param == "总计" or selected_ws_col == "合计":
                                        st.info("ℹ️ 请选择具体的 '车间—参数' 单元格以查看详情 (不支持合计行/列)。")
                                    else:
                                        st.markdown(f"#### 🔍 钻取分析: {selected_ws_col} - {selected_param}")
                                        
                                        # Filter Data matching Workshop and Parameter
                                        drill_df = filtered_alerts[
                                            (filtered_alerts['workshop'] == selected_ws_col) & 
                                            (filtered_alerts['alert_parameter'] == selected_param)
                                        ].copy()
                                        
                                        if not drill_df.empty:
                                            # 1. Timeline Chart (Bar) - Daily
                                            drill_df['date_day'] = pd.to_datetime(drill_df['alert_time']).dt.date
                                            daily_counts = drill_df.groupby('date_day').size().reset_index(name='count')
                                            
                                            fig_drill = px.bar(
                                                daily_counts,
                                                x='date_day',
                                                y='count',
                                                title=f"📅 每日报警趋势 ({selected_param})",
                                                labels={'count': '报警次数', 'date_day': '日期'},
                                                height=300
                                            )
                                            st.plotly_chart(fig_drill, use_container_width=True, key=f"drill_{selected_ws_col}_{selected_param}")
                                            
                                            # 2. Detailed Table
                                            st.markdown("##### 📋 详细报警记录列表")
                                            
                                            # Apply value extraction
                                            extracted = drill_df['alert_content'].apply(parse_alert_content_values)
                                            drill_df['measured_val'] = [x[0] if x else None for x in extracted]
                                            drill_df['standard_val'] = [x[1] if x else None for x in extracted]
                                            
                                            # Select relevant columns
                                            display_cols = ['workshop', 'alert_time', 'alert_parameter', 'alert_content', 'measured_val', 'standard_val', 'handled_by', 'handle_content']
                                            final_cols = [c for c in display_cols if c in drill_df.columns]
                                            
                                            display_df = drill_df[final_cols].copy()
                                            rename_map = {
                                                'workshop': '车间号', 
                                                'alert_time': '报警日期', 
                                                'alert_parameter': '报警类别',
                                                'alert_content': '报警信息', 
                                                'measured_val': '采集值',
                                                'standard_val': '标准值',
                                                'handled_by': '处理人', 
                                                'handle_content': '处理内容'
                                            }
                                            display_df = display_df.rename(columns=rename_map)
                                            
                                            # Format Date for Table
                                            if '报警日期' in display_df.columns:
                                                display_df['报警日期'] = pd.to_datetime(display_df['报警日期']).dt.strftime('%m-%d %H:%M')
                                            
                                            st.table(display_df.sort_values('报警日期', ascending=False).fillna(""))
                                        else:
                                            st.warning("未找到相关详细记录。")
                            else:
                                st.warning("数据中缺失 'alert_parameter' 字段，无法进行参数类别分析。")
                        else:
                            st.info(f"所选车间在 {start_date} 至 {end_date} 期间无报警数据。")
                    else:
                        st.info("暂无任何报警数据。")
                
                st.divider()
                
                # 2. Pit Entry Info
                st.markdown("### 2️⃣ 窖池入池对比")
                # Fetch Pit Entry Data
                with st.spinner("正在加载入池检验数据..."):
                    try:
                        # Construct Query
                        pe_query = """
                            SELECT workshop, AVG(starch) as avg_starch, AVG(moisture) as avg_moisture, AVG(total_acidity) as avg_acidity
                            FROM pit_inspection
                            WHERE type = '入池'
                            AND inspect_date >= :start
                            AND inspect_date <= :end
                        """
                        # Convert dates to string/date objects if needed, assuming start_date/end_date are date objects
                        params_pe = {'start': start_date, 'end': end_date}
                        
                        if selected_workshops:
                            pe_query += " AND workshop IN :workshops"
                            params_pe['workshops'] = tuple(selected_workshops)
                            
                        pe_query += " GROUP BY workshop ORDER BY workshop"
                        
                        from sqlalchemy import create_engine, text
                        import plotly.graph_objects as go
                        
                        pe_engine = create_engine(db_url)
                        
                        pe_df = pd.read_sql(text(pe_query), pe_engine, params=params_pe)
                        
                        if not pe_df.empty:
                            # 1. Radar Charts
                            with st.expander("📊 入池关键指标雷达图 (已归一化，最大值为1)", expanded=True):
                                # Calculate Max for Normalization
                                max_starch = pe_df['avg_starch'].max() or 1
                                max_moisture = pe_df['avg_moisture'].max() or 1
                                max_acidity = pe_df['avg_acidity'].max() or 1
                                
                                # Radar Chart Columns
                                cols = st.columns(len(selected_workshops))
                                
                                for idx, row in pe_df.iterrows():
                                    ws_name = row['workshop']
                                    
                                    col_idx = 0
                                    if ws_name in selected_workshops:
                                         col_idx = selected_workshops.index(ws_name)
                                    
                                    with cols[col_idx]:
                                        
                                        # Normalize
                                        val_starch = row['avg_starch']
                                        val_moisture = row['avg_moisture']
                                        val_acidity = row['avg_acidity']
                                        
                                        # Display Values above chart
                                        st.markdown(
                                            f"""
                                            <div style="text-align: center; font-size: 0.85em; margin-bottom: 5px; color: #555;">
                                                <b>淀粉:</b> {val_starch:.1f} | 
                                                <b>水分:</b> {val_moisture:.1f} | 
                                                <b>酸度:</b> {val_acidity:.2f}
                                            </div>
                                            """,
                                            unsafe_allow_html=True
                                        )

                                        fig_radar = go.Figure()

                                        norm_starch = val_starch / max_starch if max_starch > 0 else 0
                                        norm_moisture = val_moisture / max_moisture if max_moisture > 0 else 0
                                        norm_acidity = val_acidity / max_acidity if max_acidity > 0 else 0
                                        
                                        categories = ['淀粉', '含水率', '酸度']
                                        r_vals = [norm_starch, norm_moisture, norm_acidity]
                                        r_vals += [r_vals[0]]
                                        
                                        theta_vals = categories + [categories[0]]
                                        
                                        # For hover: Original Values
                                        hover_vals = [val_starch, val_moisture, val_acidity]
                                        hover_vals += [hover_vals[0]]
                                        
                                        fig_radar.add_trace(go.Scatterpolar(
                                            r=r_vals,
                                            theta=theta_vals,
                                            fill='toself',
                                            name=ws_name,
                                            line_color='#1E88E5',
                                            customdata=hover_vals,
                                            hovertemplate="%{theta}: <b>%{customdata:.2f}</b><extra></extra>" 
                                        ))
                                        
                                        fig_radar.update_layout(
                                            polar=dict(
                                                radialaxis=dict(
                                                    visible=True,
                                                    range=[0, 1.05] # Slightly above 1 for spacing
                                                )
                                            ),
                                            title=dict(
                                                text=f"{ws_name}",
                                                x=0.5,
                                                font=dict(size=14)
                                            ),
                                            height=300,
                                            margin=dict(l=30, r=30, t=40, b=30),
                                            showlegend=False
                                        )
                                        
                                        st.plotly_chart(fig_radar, use_container_width=True, key=f"radar_{ws_name}")

                            # 2. Pivot Table
                            with st.expander("📋 数据明细对比表", expanded=True):
                                try:
                                    # pe_df cols: workshop, avg_starch, avg_moisture, avg_acidity
                                    # Check if empty calculated above
                                    pivot_data = pe_df.set_index('workshop')[['avg_starch', 'avg_moisture', 'avg_acidity']].T
                                    pivot_data.index = ['淀粉', '含水率', '酸度']
                                    
                                    st.dataframe(
                                        pivot_data.style.format("{:.2f}"), 
                                        use_container_width=True
                                    )
                                except Exception as e:
                                    st.error(f"生成对比表失败: {e}")

                            # 3. Trend Charts
                            with st.expander("📈 每日指标中位数趋势", expanded=True):
                                # Trend Analysis
                                with st.spinner("正在加载每日趋势数据..."):
                                    try:
                                        # Query Raw Data for Median Calculation
                                        trend_query = """
                                            SELECT inspect_date, workshop, starch, moisture, total_acidity 
                                            FROM pit_inspection 
                                            WHERE type = '入池'
                                            AND inspect_date >= :start AND inspect_date <= :end
                                        """
                                        params_trend = {'start': start_date, 'end': end_date}
                                        
                                        if selected_workshops:
                                            trend_query += " AND workshop IN :workshops"
                                            params_trend['workshops'] = tuple(selected_workshops)
                                            
                                        trend_query += " ORDER BY inspect_date"
                                        
                                        raw_trend_df = pd.read_sql(text(trend_query), pe_engine, params=params_trend)
                                        
                                        if not raw_trend_df.empty:
                                            # Calculate Median per Day per Workshop
                                            daily_median = raw_trend_df.groupby(['inspect_date', 'workshop'])[['starch', 'moisture', 'total_acidity']].median().reset_index()
                                            
                                            # Workshop Filter for Trends
                                            trend_workshops = st.multiselect(
                                                "选择趋势对比车间", 
                                                options=selected_workshops, 
                                                default=selected_workshops,
                                                key="trend_ws_select"
                                            )
                                            
                                            if trend_workshops:
                                                # Filter Data
                                                chart_df = daily_median[daily_median['workshop'].isin(trend_workshops)]
                                                
                                                # Create 3 Line Charts - Stacked Vertically
                                                # Compact layout
                                                common_layout = dict(
                                                    height=280,
                                                    margin=dict(l=20, r=20, t=30, b=10),
                                                )
                                                
                                                fig_t1 = px.line(chart_df, x='inspect_date', y='starch', color='workshop', markers=True, title="每日淀粉中位数走势")
                                                fig_t1.update_layout(**common_layout, yaxis_title="淀粉", xaxis_title=None)
                                                st.plotly_chart(fig_t1, use_container_width=True)
                                                
                                                fig_t2 = px.line(chart_df, x='inspect_date', y='moisture', color='workshop', markers=True, title="每日水分中位数走势")
                                                fig_t2.update_layout(**common_layout, yaxis_title="含水率", xaxis_title=None)
                                                st.plotly_chart(fig_t2, use_container_width=True)
                                                
                                                fig_t3 = px.line(chart_df, x='inspect_date', y='total_acidity', color='workshop', markers=True, title="每日酸度中位数走势")
                                                fig_t3.update_layout(**common_layout, yaxis_title="酸度", xaxis_title=None)
                                                st.plotly_chart(fig_t3, use_container_width=True)

                                            else:
                                                st.info("请选择至少一个车间进行对比。")
                                        else:
                                            st.info("无每日明细数据。")
                                            
                                    except Exception as e:
                                        st.error(f"加载趋势数据失败: {e}")

                            # 4. Interval Distribution
                            with st.expander("📊 各指标区间分布占比 (8区间)", expanded=True):
                                with st.spinner("正在计算区间分布..."):
                                    try:
                                        # Query Raw Data (Re-using similar logic but focused on distribution columns)
                                        dist_query = """
                                            SELECT workshop, starch, moisture, total_acidity 
                                            FROM pit_inspection 
                                            WHERE type = '入池'
                                            AND inspect_date >= :start AND inspect_date <= :end
                                        """
                                        params_dist = {'start': start_date, 'end': end_date}
                                        
                                        if selected_workshops:
                                            dist_query += " AND workshop IN :workshops"
                                            params_dist['workshops'] = tuple(selected_workshops)
                                            
                                        raw_dist_df = pd.read_sql(text(dist_query), pe_engine, params=params_dist)
                                        
                                        if not raw_dist_df.empty:
                                            import numpy as np
                                            
                                            # Helper for plotting
                                            def plot_interval_distribution(metric, title, unit="", col_container=None):
                                                # Ensure numeric
                                                raw_dist_df[metric] = pd.to_numeric(raw_dist_df[metric], errors='coerce')
                                                valid_df = raw_dist_df.dropna(subset=[metric]).copy()
                                                if valid_df.empty: 
                                                    if col_container: col_container.info(f"{title}: 无有效数据")
                                                    return
                                                
                                                min_v = valid_df[metric].min()
                                                max_v = valid_df[metric].max()
                                                
                                                if min_v == max_v:
                                                    if col_container: col_container.info(f"{title}: 数据单一 (Val: {min_v})")
                                                    return

                                                # 8 Bins
                                                bins = np.linspace(min_v, max_v, 9)
                                                # Create labels "min-max"
                                                labels = [f"{bins[i]:.2f}-{bins[i+1]:.2f}" for i in range(8)]
                                                
                                                valid_df[f'{metric}_bin'] = pd.cut(valid_df[metric], bins=bins, labels=labels, include_lowest=True)
                                                
                                                # Calc Percentage
                                                dist_data = valid_df.groupby(['workshop', f'{metric}_bin'], observed=False).size().reset_index(name='count')
                                                ws_counts = dist_data.groupby('workshop')['count'].transform('sum')
                                                dist_data['percentage'] = (dist_data['count'] / ws_counts * 100).fillna(0)
                                                
                                                # Pivot: Rows=Bin, Cols=Workshop
                                                pivot_dist = dist_data.pivot_table(
                                                    index=f'{metric}_bin', 
                                                    columns='workshop', 
                                                    values='percentage', 
                                                    fill_value=0
                                                )
                                                
                                                # Heatmap Style
                                                styled_df = pivot_dist.style.format("{:.1f}%").background_gradient(cmap="YlGnBu", axis=None)
                                                
                                                if col_container:
                                                    col_container.markdown(f"**{title}**")
                                                    col_container.dataframe(styled_df, use_container_width=True)
                                                else:
                                                    st.markdown(f"**{title}**")
                                                    st.dataframe(styled_df, use_container_width=True)

                                            # Display side by side
                                            d_cols = st.columns(3)
                                            plot_interval_distribution('starch', '淀粉分布', '', d_cols[0])
                                            plot_interval_distribution('moisture', '水分分布', '%', d_cols[1])
                                            plot_interval_distribution('total_acidity', '酸度分布', '', d_cols[2])
                                                
                                        else:
                                            st.info("无数据用于分布分析。")
                                            
                                    except Exception as e:
                                        st.error(f"加载分布数据失败: {e}")

                            # 5. Box Plot Distribution
                            with st.expander("📊 各指标箱线图分布", expanded=True):
                                with st.spinner("正在生成箱线图..."):
                                    try:
                                        # Query Data (Re-using query logic for isolation)
                                        box_query = """
                                            SELECT workshop, starch, moisture, total_acidity 
                                            FROM pit_inspection 
                                            WHERE type = '入池'
                                            AND inspect_date >= :start AND inspect_date <= :end
                                        """
                                        params_box = {'start': start_date, 'end': end_date}
                                        
                                        if selected_workshops:
                                            box_query += " AND workshop IN :workshops"
                                            params_box['workshops'] = tuple(selected_workshops)
                                            
                                        raw_box_df = pd.read_sql(text(box_query), pe_engine, params=params_box)
                                        
                                        if not raw_box_df.empty:
                                            # Clean Data
                                            raw_box_df['starch'] = pd.to_numeric(raw_box_df['starch'], errors='coerce')
                                            raw_box_df['moisture'] = pd.to_numeric(raw_box_df['moisture'], errors='coerce')
                                            raw_box_df['total_acidity'] = pd.to_numeric(raw_box_df['total_acidity'], errors='coerce')
                                            
                                            # Common Box Plot Layout
                                            box_layout = dict(height=350, margin=dict(l=20, r=20, t=40, b=20))
                                            
                                            b_cols = st.columns(3)
                                            
                                            with b_cols[0]:
                                                # 1. Starch
                                                fig_b1 = px.box(raw_box_df, x='workshop', y='starch', color='workshop', title="淀粉分布箱线图", points="outliers")
                                                fig_b1.update_layout(**box_layout, yaxis_title="淀粉", xaxis_title=None)
                                                st.plotly_chart(fig_b1, use_container_width=True)
                                            
                                            with b_cols[1]:
                                                # 2. Moisture
                                                fig_b2 = px.box(raw_box_df, x='workshop', y='moisture', color='workshop', title="水分分布箱线图", points="outliers")
                                                fig_b2.update_layout(**box_layout, yaxis_title="含水率", xaxis_title=None)
                                                st.plotly_chart(fig_b2, use_container_width=True)
                                            
                                            with b_cols[2]:
                                                # 3. Acidity
                                                fig_b3 = px.box(raw_box_df, x='workshop', y='total_acidity', color='workshop', title="酸度分布箱线图", points="outliers")
                                                fig_b3.update_layout(**box_layout, yaxis_title="酸度", xaxis_title=None)
                                                st.plotly_chart(fig_b3, use_container_width=True)
                                            
                                        else:
                                            st.info("无数据用于箱线图分析。")
                                            
                                    except Exception as e:
                                        st.error(f"加载箱线图失败: {e}")
                        else:
                            st.info("所选范围无入池数据。")
                            
                    except Exception as e:
                        st.error(f"加载入池数据失败: {e}")
                
                st.divider()

                # 3. Pit Exit Info
                st.markdown("### 3️⃣ 窖池出池对比")
                
                with st.spinner("正在加载出池数据..."):
                    try:
                        # 1. Fetch Raw Data once for all analyses
                        px_query = """
                            SELECT inspect_date, workshop, alcohol, starch, total_acidity, sugar, moisture 
                            FROM pit_inspection 
                            WHERE type = '出池'
                            AND inspect_date >= :start AND inspect_date <= :end
                        """
                        params_px = {'start': start_date, 'end': end_date}
                        
                        if selected_workshops:
                            px_query += " AND workshop IN :workshops"
                            params_px['workshops'] = tuple(selected_workshops)
                        
                        px_raw_df = pd.read_sql(text(px_query), pe_engine, params=params_px)
                        
                        if not px_raw_df.empty:
                            # Clean numeric columns
                            metrics_map = {
                                'alcohol': '酒精度', 
                                'starch': '淀粉', 
                                'total_acidity': '酸度', 
                                'sugar': '糖分', 
                                'moisture': '水分'
                            }
                            metrics_list = list(metrics_map.keys())
                            
                            for m in metrics_list:
                                px_raw_df[m] = pd.to_numeric(px_raw_df[m], errors='coerce')
                                
                            # --- 1. Radar Charts (Aggregated) ---
                            with st.expander("📊 出池关键指标雷达图 (已归一化，最大值为1)", expanded=True):
                                # Aggregate Averages
                                px_avg = px_raw_df.groupby('workshop')[metrics_list].mean().reset_index()
                                
                                # Max values for normalization
                                max_vals = {m: (px_avg[m].max() or 1) for m in metrics_list}
                                
                                r_cols = st.columns(len(selected_workshops))
                                for idx, row in px_avg.iterrows():
                                    ws_name = row['workshop']
                                    # Find column index
                                    c_idx = 0
                                    if ws_name in selected_workshops:
                                         c_idx = selected_workshops.index(ws_name)
                                         
                                    with r_cols[c_idx]:
                                        # Display Values
                                        val_str_list = [f"<b>{metrics_map[m]}:</b> {row[m]:.2f}" for m in metrics_list]
                                        val_html = " | ".join(val_str_list)
                                        
                                        st.markdown(
                                            f"""<div style="text-align: center; font-size: 0.8em; margin-bottom: 5px; color: #555;">
                                                {val_html}
                                            </div>""", 
                                            unsafe_allow_html=True
                                        )
                                        
                                        # Plot Radar
                                        fig_r = go.Figure()
                                        norm_vals = [row[m] / max_vals[m] if max_vals[m] > 0 else 0 for m in metrics_list]
                                        cat_labels = [metrics_map[m] for m in metrics_list]
                                        
                                        # Close loop
                                        r_vals = norm_vals + [norm_vals[0]]
                                        theta_vals = cat_labels + [cat_labels[0]]
                                        hover_vals = [row[m] for m in metrics_list] + [row[metrics_list[0]]]
                                        
                                        fig_r.add_trace(go.Scatterpolar(
                                            r=r_vals, theta=theta_vals, fill='toself', name=ws_name,
                                            customdata=hover_vals,
                                            hovertemplate="%{theta}: <b>%{customdata:.2f}</b><extra></extra>"
                                        ))
                                        fig_r.update_layout(
                                            polar=dict(radialaxis=dict(visible=True, range=[0, 1.05])),
                                            title=dict(text=ws_name, x=0.5, font=dict(size=14)),
                                            height=300, margin=dict(l=30, r=30, t=30, b=30),
                                            showlegend=False
                                        )
                                        st.plotly_chart(fig_r, use_container_width=True, key=f"px_radar_{ws_name}")
                            
                            # --- 2. Pivot Table ---
                            with st.expander("📋 数据明细对比表", expanded=True):
                                # Pivot: Metrics x Workshops
                                pivot_px = px_avg.set_index('workshop')[metrics_list].T
                                pivot_px.index = [metrics_map[m] for m in metrics_list]
                                st.dataframe(pivot_px.style.format("{:.2f}"), use_container_width=True)
                                
                            # --- 3. Trends ---
                            with st.expander("📈 每日指标中位数趋势", expanded=True):
                                # Daily Median
                                px_daily = px_raw_df.groupby(['inspect_date', 'workshop'])[metrics_list].median().reset_index()
                                
                                # Multiselect
                                px_trend_ws = st.multiselect("选择趋势对比车间", options=selected_workshops, default=selected_workshops, key="px_trend_sel")
                                if px_trend_ws:
                                    t_df = px_daily[px_daily['workshop'].isin(px_trend_ws)]
                                    
                                    # Vertical Stack
                                    common_layout = dict(height=250, margin=dict(l=20, r=20, t=30, b=10))
                                    
                                    for m in metrics_list:
                                        fig_t = px.line(t_df, x='inspect_date', y=m, color='workshop', markers=True, title=f"每日{metrics_map[m]}中位数")
                                        fig_t.update_layout(**common_layout, yaxis_title=metrics_map[m], xaxis_title=None)
                                        st.plotly_chart(fig_t, use_container_width=True)
                                else:
                                    st.info("请选择车间。")

                            # --- 4. Interval Distribution (Heatmap) ---
                            with st.expander("📊 各指标区间分布占比 (8区间)", expanded=True):
                                import numpy as np
                                
                                def plot_px_dist(metric, title, container):
                                    valid = px_raw_df.dropna(subset=[metric]).copy()
                                    if valid.empty: return
                                    min_v, max_v = valid[metric].min(), valid[metric].max()
                                    if min_v == max_v: 
                                        container.info(f"{title}: 数据单一")
                                        return
                                    
                                    bins = np.linspace(min_v, max_v, 9)
                                    labels = [f"{bins[i]:.2f}-{bins[i+1]:.2f}" for i in range(8)]
                                    valid[f'{metric}_bin'] = pd.cut(valid[metric], bins=bins, labels=labels, include_lowest=True)
                                    
                                    d_data = valid.groupby(['workshop', f'{metric}_bin'], observed=False).size().reset_index(name='count')
                                    ws_sum = d_data.groupby('workshop')['count'].transform('sum')
                                    d_data['pct'] = (d_data['count'] / ws_sum * 100).fillna(0)
                                    
                                    p_table = d_data.pivot_table(index=f'{metric}_bin', columns='workshop', values='pct', fill_value=0)
                                    styled = p_table.style.format("{:.1f}%").background_gradient(cmap="YlGnBu", axis=None)
                                    container.markdown(f"**{title}**")
                                    container.dataframe(styled, use_container_width=True)

                                # Grid 3 + 2
                                c1, c2, c3 = st.columns(3)
                                plot_px_dist('alcohol', '酒精度分布', c1)
                                plot_px_dist('starch', '淀粉分布', c2)
                                plot_px_dist('total_acidity', '酸度分布', c3)
                                
                                c4, c5 = st.columns(2)
                                plot_px_dist('sugar', '糖分分布', c4)
                                plot_px_dist('moisture', '水分分布', c5)

                            # --- 5. Box Plots ---
                            with st.expander("📊 各指标箱线图分布", expanded=True):
                                box_layout = dict(height=350, margin=dict(l=20, r=20, t=40, b=20))
                                
                                # Grid 3 + 2
                                b1, b2, b3 = st.columns(3)
                                with b1:
                                    f1 = px.box(px_raw_df, x='workshop', y='alcohol', color='workshop', title="酒精度箱线图")
                                    f1.update_layout(**box_layout, yaxis_title="酒精度", xaxis_title=None)
                                    st.plotly_chart(f1, use_container_width=True)
                                with b2:
                                    f2 = px.box(px_raw_df, x='workshop', y='starch', color='workshop', title="淀粉箱线图")
                                    f2.update_layout(**box_layout, yaxis_title="淀粉", xaxis_title=None)
                                    st.plotly_chart(f2, use_container_width=True)
                                with b3:
                                    f3 = px.box(px_raw_df, x='workshop', y='total_acidity', color='workshop', title="酸度箱线图")
                                    f3.update_layout(**box_layout, yaxis_title="酸度", xaxis_title=None)
                                    st.plotly_chart(f3, use_container_width=True)
                                
                                b4, b5 = st.columns(2)
                                with b4:
                                    f4 = px.box(px_raw_df, x='workshop', y='sugar', color='workshop', title="糖分箱线图")
                                    f4.update_layout(**box_layout, yaxis_title="糖分", xaxis_title=None)
                                    st.plotly_chart(f4, use_container_width=True)
                                with b5:
                                    f5 = px.box(px_raw_df, x='workshop', y='moisture', color='workshop', title="水分箱线图")
                                    f5.update_layout(**box_layout, yaxis_title="水分", xaxis_title=None)
                                    st.plotly_chart(f5, use_container_width=True)

                        else:
                            st.info("所选范围无出池数据。")
                            
                    except Exception as e:
                        st.error(f"加载出池数据失败: {e}")
                
                st.divider()

                # 4. Quality/Tasting Info
                st.markdown("### 4️⃣ 质量检验对比")
                
                with st.expander("📉 各车间分等级降级/变动矩阵 (Downgrade Matrix)", expanded=True):
                    with st.spinner("正在生成矩阵分析..."):
                        try:
                            # 1. Query Data
                            q_query = """
                                SELECT workshop, rank, rating, inspect_date
                                FROM quality_inspection
                                WHERE inspect_date >= :start AND inspect_date <= :end
                            """
                            params_q = {'start': start_date, 'end': end_date}
                            
                            if selected_workshops:
                                q_query += " AND workshop IN :workshops"
                                params_q['workshops'] = tuple(selected_workshops)
                                
                            q_df = pd.read_sql(text(q_query), pe_engine, params=params_q)
                            
                            if not q_df.empty:
                                # 2. Preprocess
                                q_df['rank'] = q_df['rank'].fillna('Unknown')
                                q_df['rating'] = q_df['rating'].fillna('Unknown')
                                q_df['is_downgrade'] = q_df['rank'] != q_df['rating']
                                
                                # 3. Aggregation
                                agg = q_df.groupby(['workshop', 'rank']).agg(
                                    total_count=('rank', 'count'),
                                    downgrade_count=('is_downgrade', 'sum')
                                ).reset_index()
                                
                                agg['ratio'] = (agg['downgrade_count'] / agg['total_count'] * 100).round(1)

                                # 4. Prepare Pivot Table for Display
                                # Format content: "Ratio% (Count/Total)"
                                agg['cell_text'] = agg.apply(
                                    lambda x: f"{x['ratio']:.1f}% ({x['downgrade_count']}/{x['total_count']})", 
                                    axis=1
                                )
                                
                                # Pivot: Index=Rank, Columns=Workshop, Values=cell_text
                                matrix_df = agg.pivot(index='rank', columns='workshop', values='cell_text').fillna("-")
                                
                                # Sort Ranks if possible (Alpha for now, or define custom order)
                                matrix_df = matrix_df.sort_index()
                                
                                st.markdown("##### 📄 各车间分等级变动数据表")
                                st.caption("说明: 表格内容为 **变动比例% (变动批次/总检测批次)**。点击单元格可查看下方趋势图。")
                                
                                # Display Table with Selection
                                event = st.dataframe(
                                    matrix_df,
                                    use_container_width=True,
                                    on_select="rerun",
                                    selection_mode=["single-row", "single-column"],
                                    key="qa_matrix_table_select"
                                )
                                
                                # Debug: Show selection state to help user troubleshooting
                                if event and event.selection:
                                     # Only show if something is selected to avoid clutter
                                     if len(event.selection.get('rows', [])) > 0 or len(event.selection.get('columns', [])) > 0:
                                         st.caption(f"当前选中: 行 {event.selection.get('rows')} / 列 {event.selection.get('columns')}")
                                
                                # Handle Selection
                                # st.dataframe selection returns: {'rows': [int], 'columns': [str]}
                                if event and event.selection and event.selection.get('rows') and event.selection.get('columns'):
                                    # Get Selected Workshop (Column) and Rank (Row)
                                    sel_row_idx = event.selection['rows'][0]
                                    sel_col_name = event.selection['columns'][0]
                                    
                                    sel_ws = sel_col_name
                                    sel_rank = matrix_df.index[sel_row_idx]
                                    
                                    st.divider()
                                    st.markdown(f"#### 🔎 {sel_ws} - {sel_rank} 每日降级/变动趋势分析")
                                    
                                    # Filter Data
                                    drill_df = q_df[(q_df['workshop'] == sel_ws) & (q_df['rank'] == sel_rank)].copy()
                                    
                                    if not drill_df.empty:
                                        # Convert to datetime for resampling
                                        drill_df['inspect_date'] = pd.to_datetime(drill_df['inspect_date'])
                                        
                                        # Aggregate by 7-Day Cycle
                                        daily_agg = drill_df.set_index('inspect_date').resample('7D').agg(
                                            total=('rank', 'count'),
                                            downgrade_count=('is_downgrade', 'sum')
                                        ).reset_index()
                                        
                                        daily_agg['ratio'] = (daily_agg['downgrade_count'] / daily_agg['total'] * 100).round(1)
                                        daily_agg = daily_agg.sort_values('inspect_date')
                                        
                                        # Create Combo Chart
                                        from plotly.subplots import make_subplots
                                        fig_drill = make_subplots(specs=[[{"secondary_y": True}]])
                                        
                                        # Bar: Count
                                        fig_drill.add_trace(
                                            go.Bar(
                                                x=daily_agg['inspect_date'], 
                                                y=daily_agg['downgrade_count'],
                                                name="降级/变动批次",
                                                marker_color='#EF553B',
                                                opacity=0.6,
                                                text=daily_agg['downgrade_count'],
                                                textposition='auto',
                                                hovertemplate="开始日期: %{x|%Y-%m-%d}<br>降级批次: %{y}<extra></extra>"
                                            ),
                                            secondary_y=False
                                        )
                                        
                                        # Line: Ratio
                                        fig_drill.add_trace(
                                            go.Scatter(
                                                x=daily_agg['inspect_date'], 
                                                y=daily_agg['ratio'],
                                                name="变动比例(%)",
                                                mode='lines+markers',
                                                line=dict(color='#636EFA', width=3),
                                                marker=dict(size=8),
                                                text=daily_agg['ratio'].apply(lambda x: f"{x}%"),
                                                textposition="top center",
                                                hovertemplate="开始日期: %{x|%Y-%m-%d}<br>变动比例: %{y}%<extra></extra>"
                                            ),
                                            secondary_y=True
                                        )
                                        
                                        fig_drill.update_layout(
                                            title=f"📅 变动趋势 (7天周期): {sel_ws} - {sel_rank}",
                                            xaxis_title="周期开始日期",
                                            yaxis_title="降级批次 (次)",
                                            yaxis2_title="变动比例 (%)",
                                            hovermode="x unified",
                                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                                        )
                                        fig_drill.update_yaxes(title_text="降级批次", secondary_y=False)
                                        fig_drill.update_yaxes(title_text="变动比例 (%)", range=[0, 105], secondary_y=True)
                                        
                                        st.plotly_chart(fig_drill, use_container_width=True)
                                    else:
                                        st.warning("该组合下无详细数据。")
                                
                            else:
                                st.info("无相关质检数据。")
                        except Exception as e:
                            st.error(f"矩阵生成错误: {e}")

    elif analysis_type == "窖池入池分析":
        from src.data.query import get_pit_data, get_unique_pit_values
        import plotly.express as px
        import plotly.graph_objects as go
        import datetime
        import pandas as pd
        
        st.write("## 窖池入池数据统计分析")
        
        # --- Filters ---
        st.sidebar.markdown("### 筛选条件")
        try:
            workshops = ["全部"] + get_unique_pit_values(db_url, "workshop")
            teams = ["全部"] + get_unique_pit_values(db_url, "team")
        except:
            workshops, teams = ["全部"], ["全部"]
            
        sel_ws = st.sidebar.selectbox("车间", workshops, key="pe_ws")
        sel_team = st.sidebar.selectbox("班组", teams, key="pe_team")
        
        today = datetime.date.today()
        # Default last 60 days to see trends
        start_date = st.sidebar.date_input("开始日期", today - datetime.timedelta(days=60), key="pe_start")
        end_date = st.sidebar.date_input("结束日期", today, key="pe_end")
        
            # --- Data Fetching ---
        with st.spinner("正在加载入池数据..."):
            df = get_pit_data(
                db_url,
                workshop=sel_ws,
                team=sel_team,
                type_val="入池", # Hardcode to Entry
                start_date=start_date,
                end_date=end_date,
                limit=None # Fetch all data
            )
            
            # --- Global Data Cleaning for Analysis ---
            # User Request: Filter out acidity < 1 or > 5, moisture > 80
            if not df.empty:
                df['total_acidity'] = pd.to_numeric(df['total_acidity'], errors='coerce')
                df['moisture'] = pd.to_numeric(df['moisture'], errors='coerce')
                
                original_count = len(df)
                
                # Filter Conditions
                cond_acid = (df['total_acidity'] >= 1) & (df['total_acidity'] <= 5)
                cond_moist = (df['moisture'] <= 80)
                
                df = df[cond_acid & cond_moist]
                
                filtered_count = len(df)
                if original_count != filtered_count:
                    st.toast(f"已自动过滤 {original_count - filtered_count} 条异常数据 (酸度<1 或 >5, 水分>80)", icon="🧹")
            
        if df.empty:
            st.warning("未查询到符合条件的入池数据。请调整筛选条件。")
        else:
            st.write(f"共分析 **{len(df)}** 条入池记录")
            
            # --- 1. Key Metrics Cards ---
            st.subheader("1. 关键指标概览 (平均值)")
            
            avg_acidity = df['total_acidity'].mean()
            avg_starch = df['starch'].mean()
            avg_moisture = df['moisture'].mean()
            
            k1, k2, k3 = st.columns(3)
            k1.metric("平均酸度", f"{avg_acidity:.2f}", help="所有筛选数据的平均酸度")
            k2.metric("平均淀粉", f"{avg_starch:.2f}%")
            k3.metric("平均含水率", f"{avg_moisture:.2f}%")
            
            st.divider()
            
            st.divider()
            
            # --- Common Workshop Selection for Comparison ---
            st.subheader("多车间对比设置 (Trend & Radar)")
            # Remove "全部" for multiselect options
            avail_ws_compare = [w for w in workshops if w != "全部"]
            # Default to global selection if valid, else top 2
            def_ws = [sel_ws] if sel_ws in avail_ws_compare else avail_ws_compare[:2] if len(avail_ws_compare)>=2 else avail_ws_compare
            
            selected_compare_ws = st.multiselect("选择要对比的车间", avail_ws_compare, default=def_ws, key="pe_compare_ws")
            
            if not selected_compare_ws:
                 st.info("请选择至少一个车间进行对比分析。")
            else:
                # --- 2. Trend Analysis (Multi-Workshop) ---
                st.subheader("2. 每日平均指标趋势 (按车间对比)")
                
                # Fetch data for selected workshops
                trend_df_multi = get_pit_data(
                    db_url,
                    workshop=selected_compare_ws,
                    type_val="入池",
                    start_date=start_date,
                    end_date=end_date,
                    limit=None # Fetch all data
                )
                
                if not trend_df_multi.empty:
                    # Cleanup
                    trend_df_multi['total_acidity'] = pd.to_numeric(trend_df_multi['total_acidity'], errors='coerce')
                    # Filter Acidity < 1.0 (Consistent with global logic)
                    trend_df_multi = trend_df_multi[trend_df_multi['total_acidity'] >= 1]
                    trend_df_multi[['starch', 'moisture']] = trend_df_multi[['starch', 'moisture']].apply(pd.to_numeric, errors='coerce')
                    
                    # Group by Date and Workshop
                    daily_grp = trend_df_multi.groupby(['inspect_date', 'workshop'])[['total_acidity', 'starch', 'moisture']].mean().reset_index()
                    daily_grp = daily_grp.sort_values('inspect_date')
                    
                    # 3 separate charts
                    
                    # A. Acidity
                    st.markdown("**2.1 酸度 (Acidity)**")
                    fig_a = px.line(
                        daily_grp, x='inspect_date', y='total_acidity', color='workshop',
                        title="各车间酸度日均值趋势", markers=True
                    )
                    fig_a.update_layout(height=350, xaxis_title="检测日期", yaxis_title="酸度")
                    st.plotly_chart(fig_a, use_container_width=True)
                    
                    # B. Starch
                    st.markdown("**2.2 淀粉 (Starch)**")
                    fig_s = px.line(
                        daily_grp, x='inspect_date', y='starch', color='workshop',
                        title="各车间淀粉日均值趋势", markers=True
                    )
                    fig_s.update_layout(height=350, xaxis_title="检测日期", yaxis_title="淀粉 (%)")
                    st.plotly_chart(fig_s, use_container_width=True)
                    
                    # C. Moisture
                    st.markdown("**2.3 含水率 (Moisture)**")
                    fig_m = px.line(
                        daily_grp, x='inspect_date', y='moisture', color='workshop',
                        title="各车间水分日均值趋势", markers=True
                    )
                    fig_m.update_layout(height=350, xaxis_title="检测日期", yaxis_title="水分 (%)")
                    st.plotly_chart(fig_m, use_container_width=True)
                    
                else:
                    st.warning("所选车间在指定日期范围内无有效数据。")
            
                st.divider()
                
                # --- 3. Radar Chart Analysis (Renumbered from 4) ---
                st.subheader("3. 入池检验参数的中位数雷达图")
                st.caption("展示各车间在酸度、淀粉、含水率方面的相对表现 (中位数统计 + 动态归一化)。")
                
                # Use the SAME selected workshops
                radar_df = df[df['workshop'].isin(selected_compare_ws)]
                
                # Metrics (Pit Entry)
                metrics = ['total_acidity', 'starch', 'moisture']
                metric_names = ['酸度', '淀粉', '含水率']
                
                # Coerce numeric
                for m in metrics:
                    # Work on a slice of df to calculate global max scope
                    df[m] = pd.to_numeric(df[m], errors='coerce').fillna(0.0)
                    radar_df[m] = df.loc[radar_df.index, m] # Sync logic
                
                # Calculate MEDIAN for selected workshops
                radar_stats = radar_df.groupby('workshop')[metrics].median().reset_index()
                
                # Calculate Global Max (Median) across ALL workshops in the current query (df)
                # This ensures consistent scale even if we change selection of workshops to view
                all_ws_stats = df.groupby('workshop')[metrics].median()
                global_max = all_ws_stats.max()
                global_max = global_max.replace(0, 1) # Safety
                
                if not radar_stats.empty:
                    # Layout: 4 charts per row as requested
                    rows = list(radar_stats.iterrows())
                    cols_per_row = 4
                    
                    for i in range(0, len(rows), cols_per_row):
                        cols = st.columns(cols_per_row)
                        for j in range(cols_per_row):
                            if i + j < len(rows):
                                idx, row = rows[i+j]
                                with cols[j]:
                                    ws_name = row['workshop']
                                    
                                    # Normalize for Plotting
                                    r_vals = [row[m] / global_max[m] for m in metrics]
                                    r_vals += [r_vals[0]]
                                    
                                    theta_vals = metric_names + [metric_names[0]]
                                    
                                    # Real values for hover & display
                                    real_vals = [row[m] for m in metrics]
                                    real_vals += [real_vals[0]]
                                    
                                    # --- Display Key Metrics ---
                                    # Display in a clean, centered markdown line or mini columns
                                    m_acid = f"{row['total_acidity']:.2f}"
                                    m_starch = f"{row['starch']:.2f}%"
                                    m_moist = f"{row['moisture']:.2f}%"
                                    
                                    st.markdown(f"""
                                    <div style="text-align: center; margin-bottom: 5px; font-size: 0.9em; color: #555;">
                                        <b>酸度</b>: {m_acid} &nbsp;|&nbsp; 
                                        <b>淀粉</b>: {m_starch} &nbsp;|&nbsp; 
                                        <b>含水率</b>: {m_moist}
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    fig = go.Figure()
                                    fig.add_trace(go.Scatterpolar(
                                        r=r_vals,
                                        theta=theta_vals,
                                        fill='toself',
                                        name=ws_name,
                                        line_color='#636EFA' if j==0 else '#EF553B',
                                        hovertemplate="%{theta}: <b>%{customdata:.2f}</b><br>相对强度: %{r:.2f}",
                                        customdata=real_vals
                                    ))
                                    
                                    fig.update_layout(
                                        polar=dict(
                                            radialaxis=dict(
                                                visible=True,
                                                range=[0, 1.0] # Fixed range since we normalized against global max
                                            )
                                        ),
                                        title=dict(text=f"{ws_name} (中位数)", x=0.5),
                                        showlegend=False,
                                        height=350,
                                        margin=dict(t=50, b=30, l=40, r=40)
                                    )
                                    st.plotly_chart(fig, use_container_width=True)
                    
                    st.caption("注：采用 **中位数** 统计。图表坐标轴统一归一化（以当前选中车间中的最大值为基准），方便直观对比各车间图形饱满度。")
                    
                    st.divider()
                    st.markdown("#### 📊 车间入池主要指标对比表 (中位数)")
                    
                    # Sort workshops by custom order
                    def ws_sort_key(ws_name):
                        # Define the order priority (partial match logic)
                        order_list = [
                            "三车间", "四车间", "五车间", "六车间", 
                            "十车间东", "十车间西", 
                            "十一车间", "十二车间", "十三车间"
                        ]
                        
                        for idx, keyword in enumerate(order_list):
                            if keyword in ws_name:
                                return idx + 1 # 1-based index
                        
                        # Fallback for others (e.g. 一车间, 二车间 if they exist)
                        # Try to handle generic numbers if needed, or just push to end
                        return 999
                    
                    radar_stats['sort_key'] = radar_stats['workshop'].apply(ws_sort_key)
                    # If sort_key identical (e.g. both unknown), sort by name
                    radar_stats = radar_stats.sort_values(by=['sort_key', 'workshop'])
                    
                    # Format for table display
                    comp_df = radar_stats.copy()
                    
                    # Rename columns
                    rename_map = {
                        "workshop": "车间",
                        "total_acidity": "酸度",
                        "starch": "淀粉 (%)",
                        "moisture": "含水率 (%)"
                    }
                    comp_df = comp_df.rename(columns=rename_map)
                    
                    # Select only display columns
                    display_cols = ["车间", "酸度", "淀粉 (%)", "含水率 (%)"]
                    comp_df = comp_df[display_cols]
                    
                    # Apply Color Gradient to indicate magnitude
                    subset_cols = ["酸度", "淀粉 (%)", "含水率 (%)"]
                    
                    # Formatting: Enforce 2 decimal places
                    format_dict = {col: "{:.2f}" for col in subset_cols}
                    
                    event = st.dataframe(
                        comp_df.style
                        .background_gradient(subset=subset_cols, cmap="Blues")
                        .format(format_dict),
                        use_container_width=True,
                        hide_index=True,
                        on_select="rerun",
                        selection_mode=["single-row", "single-column"]
                    )
                    
                    # Handle Selection
                    # We need both row (Workshop) and column (Metric) to be selected for "Cell Click" analysis
                    # If only row is selected, we can default to showing all or just the raw data list as before.
                    # But the st.dataframe UI usually allows collecting both if configured.
                    
                    sel_rows = event.selection.get('rows', [])
                    sel_cols = event.selection.get('columns', [])
                    
                    if len(sel_rows) > 0:
                        selected_row_index = sel_rows[0]
                        selected_ws = comp_df.iloc[selected_row_index]["车间"]
                        
                        # Check if a specific metric column was selected
                        selected_metric_label = sel_cols[0] if len(sel_cols) > 0 else None
                        
                        # Map label to internal column name
                        # subset_cols = ["酸度", "淀粉 (%)", "含水率 (%)"]
                        # We need a reverse mapping
                        col_name_map = {
                            "酸度": "total_acidity",
                            "淀粉 (%)": "starch",
                            "含水率 (%)": "moisture"
                        }
                        
                        internal_metric = col_name_map.get(selected_metric_label)
                        
                        if internal_metric:
                            # --- Single Metric Deep Dive ---
                            st.divider()
                            st.markdown(f"### 🔍 {selected_ws} - {selected_metric_label} 详细分析")
                            
                            # Filter data
                            detail_df = df[df['workshop'] == selected_ws].copy()
                            # Ensure numeric
                            detail_df[internal_metric] = pd.to_numeric(detail_df[internal_metric], errors='coerce')
                            detail_df = detail_df.dropna(subset=[internal_metric])
                            
                            if not detail_df.empty:
                                # Layout: Stats | Histogram | Trend
                                
                                # 1. Stats
                                series = detail_df[internal_metric]
                                stats = series.describe()
                                
                                st.markdown("#### 1. 统计概览")
                                c1, c2, c3, c4 = st.columns(4)
                                c1.metric("样本数", int(stats['count']))
                                c2.metric("平均值", f"{stats['mean']:.2f}")
                                c3.metric("中位数", f"{stats['50%']:.2f}")
                                c4.metric("标准差", f"{stats['std']:.2f}")
                                
                                c5, c6, c7, c8 = st.columns(4)
                                c5.metric("最小值", f"{stats['min']:.2f}")
                                c6.metric("25%分位", f"{stats['25%']:.2f}")
                                c7.metric("75%分位", f"{stats['75%']:.2f}")
                                c8.metric("最大值", f"{stats['max']:.2f}")
                                
                                # Layout: Stats | SPC Charts (Single Row)
                                
                                st.markdown("#### 1. 过程能力与分布分析 (Process Capability & SPC)")
                                
                                import scipy.stats as stats
                                import numpy as np

                                # Process Capability Logic
                                mu, std = stats.norm.fit(detail_df[internal_metric])
                                
                                # Get Global Specs from DB
                                from src.data.specs import get_spec_dict
                                spec_dict = get_spec_dict(db_url)
                                
                                # Default Fallback (Mu +/- 4 Std)
                                def_lsl = float(mu - 4*std)
                                def_usl = float(mu + 4*std)
                                
                                # Key format: "entry_{metric_col}"
                                db_key = f"entry_{internal_metric}"
                                
                                if db_key in spec_dict:
                                    lsl_input, usl_input = spec_dict[db_key]
                                else:
                                    lsl_input, usl_input = def_lsl, def_usl

                                # Calculate Indices
                                if std > 0:
                                    Cp = (usl_input - lsl_input) / (6 * std)
                                    Cpu = (usl_input - mu) / (3 * std)
                                    Cpl = (mu - lsl_input) / (3 * std)
                                    Cpk = min(Cpu, Cpl)
                                else:
                                    Cp, Cpk = 0, 0

                                # Display Metrics
                                spc_c1, spc_c2, spc_c3, spc_c4 = st.columns(4)
                                spc_c1.metric("规格下限 (LSL)", f"{lsl_input:.2f}")
                                spc_c2.metric("规格上限 (USL)", f"{usl_input:.2f}")
                                spc_c3.metric("Cp (过程能力)", f"{Cp:.3f}")
                                spc_c4.metric("Cpk (过程绩效)", f"{Cpk:.3f}")
                                
                                # Create 3 columns for charts
                                c_dist, c_qq, c_box = st.columns(3)
                                
                                # Common Height
                                CHART_HEIGHT = 500
                                
                                # --- Chart 1: Distribution ---
                                with c_dist:
                                    # Fit Normal Distribution (Already done above)
                                    pass
                                    
                                    # Histogram
                                    fig_dist = px.histogram(
                                        detail_df, x=internal_metric, nbins=30,
                                        title=f"分布拟合 (μ={mu:.2f}, σ={std:.2f})",
                                        labels={internal_metric: selected_metric_label},
                                        color_discrete_sequence=['#636EFA'],
                                        opacity=0.6,
                                        histnorm='probability density'
                                    )
                                    
                                    # Add Specification Lines
                                    fig_dist.add_vline(x=lsl_input, line_width=2, line_dash="dash", line_color="red", annotation_text="LSL")
                                    fig_dist.add_vline(x=usl_input, line_width=2, line_dash="dash", line_color="red", annotation_text="USL")
                                    
                                    # Add Actual Normal Curve (Red)
                                    x_range = np.linspace(detail_df[internal_metric].min(), detail_df[internal_metric].max(), 100)
                                    pdf = stats.norm.pdf(x_range, mu, std)
                                    fig_dist.add_trace(go.Scatter(
                                        x=x_range, y=pdf, 
                                        mode='lines', name='实际正态拟合',
                                        line=dict(color='red', width=2)
                                    ))
                                    
                                    # Add Standard Normal Curve (Green Dashed) - If config exists
                                    STANDARD_RANGES = {
                                        "total_acidity": {"min": 1.2, "max": 2.2}, 
                                        "starch": {"min": 13.0, "max": 20.0},
                                        "moisture": {"min": 54.0, "max": 62.0},
                                        "sugar": {"min": 0.5, "max": 2.5},
                                        "alcohol": {"min": 2.5, "max": 5.5}
                                    }
                                    
                                    if internal_metric in STANDARD_RANGES:
                                        std_cfg = STANDARD_RANGES[internal_metric]
                                        std_target = (std_cfg["min"] + std_cfg["max"]) / 2
                                        # Assume Process Capability Cp=1.0 i.e., Range = 6*Sigma
                                        std_sigma = (std_cfg["max"] - std_cfg["min"]) / 6
                                        
                                        # Use same x_range or wider if needed? 
                                        # Use standard range to ensure curve is visible even if data is far off
                                        x_min = min(x_range.min(), std_cfg["min"])
                                        x_max = max(x_range.max(), std_cfg["max"])
                                        x_range_std = np.linspace(x_min, x_max, 100)
                                        
                                        # User Request: Standard curve should use ACTUAL Mean (mu) to compare Spread only
                                        pdf_std = stats.norm.pdf(x_range_std, mu, std_sigma)
                                        
                                        fig_dist.add_trace(go.Scatter(
                                            x=x_range_std, y=pdf_std,
                                            mode='lines', name='标准分布 (仅参考波幅)',
                                            line=dict(color='green', dash='dash', width=2)
                                        ))
                                    
                                    fig_dist.update_layout(
                                        height=CHART_HEIGHT, 
                                        showlegend=True, 
                                        margin=dict(l=20, r=20, t=40, b=20),
                                        xaxis_title=selected_metric_label,
                                        yaxis_title="概率密度"
                                    )
                                    st.plotly_chart(fig_dist, use_container_width=True)
                                
                                # --- Chart 2: Q-Q Plot ---
                                with c_qq:
                                    # Calculate quantiles
                                    sorted_data = np.sort(detail_df[internal_metric])
                                    theoretical_q = stats.probplot(detail_df[internal_metric], dist="norm", plot=None)[0][0]
                                    
                                    fig_qq = go.Figure()
                                    fig_qq.add_trace(go.Scatter(
                                        x=theoretical_q, y=sorted_data,
                                        mode='markers', name='实测数据',
                                        marker=dict(color='#00CC96')
                                    ))
                                    
                                    # Add reference line
                                    min_q, max_q = min(theoretical_q), max(theoretical_q)
                                    fig_qq.add_trace(go.Scatter(
                                        x=[min_q, max_q],
                                        y=[min_q * std + mu, max_q * std + mu],
                                        mode='lines', name='参考线 (正态)',
                                        line=dict(color='red', dash='dash')
                                    ))
                                    
                                    fig_qq.update_layout(
                                        title=f"Q-Q 图 (正态性检验)",
                                        xaxis_title="理论分位数",
                                        yaxis_title="观测值",
                                        height=CHART_HEIGHT,
                                        margin=dict(l=20, r=20, t=40, b=20),
                                        legend=dict(x=0.02, y=0.98)
                                    )
                                    st.plotly_chart(fig_qq, use_container_width=True)
                                
                                # --- Chart 3: Box Plot ---
                                with c_box:
                                    fig_box = px.box(
                                        detail_df, y=internal_metric,
                                        title=f"箱线图 (异常值检测)",
                                        labels={internal_metric: selected_metric_label},
                                        color_discrete_sequence=['#ff7f0e'],
                                        points="all" 
                                    )
                                    fig_box.update_layout(
                                        height=CHART_HEIGHT, 
                                        margin=dict(l=20, r=20, t=40, b=20),
                                        yaxis_title=selected_metric_label
                                    )
                                    st.plotly_chart(fig_box, use_container_width=True)

                                # --- Calculations for Outliers & Stats (Hidden but needed) ---
                                # 1. Shape & Normality
                                skewness = stats.skew(detail_df[internal_metric])
                                kurt = stats.kurtosis(detail_df[internal_metric])
                                
                                # Shapiro-Wilk Test
                                if len(detail_df) <= 5000:
                                    shapiro_stat, shapiro_p = stats.shapiro(detail_df[internal_metric])
                                else:
                                    shapiro_p = 1.0

                                # 2. Outliers (IQR Method) - Needed for Box Plot Stats & Outlier List
                                Q1 = detail_df[internal_metric].quantile(0.25)
                                Q3 = detail_df[internal_metric].quantile(0.75)
                                IQR = Q3 - Q1
                                lower_bound = Q1 - 1.5 * IQR
                                upper_bound = Q3 + 1.5 * IQR
                                outliers = detail_df[(detail_df[internal_metric] < lower_bound) | (detail_df[internal_metric] > upper_bound)]
                                outlier_count = len(outliers)
                                outlier_ratio = outlier_count / len(detail_df) * 100
                                
                                # --- 2. 箱线图核心统计量 (Box Plot Statistics) ---
                                st.markdown("#### 2. 箱线图核心统计量 (Box Plot Statistics)")
                                
                                # 5-Number Summary
                                min_val = detail_df[internal_metric].min()
                                max_val = detail_df[internal_metric].max()
                                median_val = detail_df[internal_metric].median()
                                
                                box_stats = {
                                    "统计量": ["最小值 (Min)", "下四分位数 (Q1)", "中位数 (Median)", "上四分位数 (Q3)", "最大值 (Max)", "四分位距 (IQR)", "下边缘 (Lower Fence)", "上边缘 (Upper Fence)"],
                                    "数值": [min_val, Q1, median_val, Q3, max_val, IQR, lower_bound, upper_bound],
                                    "含义说明": [
                                        "全样本中的最低实测值。如果小于下边缘，说明存在极低异常值。",
                                        "25%分位数。25%的数据小于此值。它是箱体的底部，代表核心数据的下限。",
                                        "中位数。将数据从小到大排列，位于正中间的数值。比平均值更能代表大多数情况（不受极端值影响）。",
                                        "75%分位数。75%的数据小于此值。它是箱体的顶部，代表核心数据的上限。",
                                        "全样本中的最高实测值。如果大于上边缘，说明存在极高异常值。",
                                        "四分位距 (Q3-Q1)。箱体的高度，反映了中间50%主流数据的波动范围。IQR越小，生产越稳定。",
                                        "下边缘 (Q1 - 1.5*IQR)。统计学上判定'偏低异常'的警戒线。低于此线的数据通常被视为异常波动。",
                                        "上边缘 (Q3 + 1.5*IQR)。统计学上判定'偏高异常'的警戒线。高于此线的数据通常被视为异常波动。"
                                    ]
                                }
                                st.dataframe(pd.DataFrame(box_stats).style.format({"数值": "{:.2f}"}), use_container_width=True, hide_index=True)
                                
                                with st.expander("📖 如何解读箱体图 (Box Plot Guide)"):
                                    st.markdown("""
                                    **1. 包含的数据点**
                                    - **最小值 (Min)**: 数据的最小数值（若有异常值，可能小于下边缘）。
                                    - **下四分位数 (Q1)**: 数据从小到大排序后，25%位置上的值，构成箱体下边界。
                                    - **中位数 (Median/Q2)**: 数据排序后位于中间的值，是箱体内的那条线。
                                    - **上四分位数 (Q3)**: 数据从小到大排序后，75%位置上的值，构成箱体上边界。
                                    - **最大值 (Max)**: 数据的最大数值（若有异常值，可能大于上边缘）。
                                    - **四分位距 (IQR)**: Q3 - Q1，衡量数据中间50%的分布范围。
                                    - **异常值 (Outliers)**: 超出“上边缘”（Q3 + 1.5*IQR）或“下边缘”（Q1 - 1.5*IQR）的数据。

                                    **2. 图形解读**
                                    - **箱体**: 表示数据中间50%的分布范围（Q1到Q3）。
                                    - **中位数线**: 指示数据的中心位置。
                                    - **须线**: 延伸到除去异常值后的最大/小范围（Plotly中通常为 Fence 范围内的极值）。
                                    - **异常值点**: 单独显示的离群点。
                                    - **形态分析**: 
                                        - 如果中位数偏向箱体上方，说明数据左偏；
                                        - 如果箱体很长，说明数据分布较散；
                                        - 如果有很多异常值点，说明生产过程可能不稳定。
                                    """)

                                # Show Outlier Details (Attached to Box Plot Section now)
                                if not outliers.empty:
                                    st.markdown(f"**🚨 异常值明细列表 (其中 {selected_metric_label} < {lower_bound:.2f} 或 > {upper_bound:.2f})**")
                                    
                                    # Display relevant columns
                                    out_cols = ['inspect_date', 'team', 'pit_no', 'layer', 'total_acidity', 'starch', 'moisture']
                                    # Ensure cols exist
                                    out_cols = [c for c in out_cols if c in detail_df.columns]
                                    
                                    out_df_disp = outliers[out_cols].copy()
                                    
                                    col_map_out = {
                                        'inspect_date': '日期', 'team': '班组', 'pit_no': '窖号', 'layer': '层次',
                                        'total_acidity': '酸度', 'starch': '淀粉', 'moisture': '水分'
                                    }
                                    out_df_disp = out_df_disp.rename(columns=col_map_out)
                                    
                                    # Format metrics
                                    fmt_dict = {}
                                    if '酸度' in out_df_disp.columns: fmt_dict['酸度'] = "{:.2f}"
                                    if '淀粉' in out_df_disp.columns: fmt_dict['淀粉'] = "{:.1f}"
                                    if '水分' in out_df_disp.columns: fmt_dict['水分'] = "{:.1f}"
                                    
                                    st.dataframe(
                                        out_df_disp.style.format(fmt_dict),
                                        use_container_width=True,
                                        hide_index=True
                                    )

                                # --- 3. 数据分布区间占比 (Range Distribution) ---
                                st.markdown("#### 3. 数据分布区间占比 (Range Distribution)")
                                
                                # Auto-binning: User requested 8 bins
                                range_series = detail_df[internal_metric]
                                
                                # Calculate bins
                                n_bins = 8
                                bin_counts = range_series.value_counts(bins=n_bins, sort=False)
                                
                                # Create DataFrame
                                dist_df = pd.DataFrame({
                                    "区间范围": bin_counts.index.astype(str),
                                    "记录数": bin_counts.values
                                })
                                
                                # Format Interval String [left, right)
                                # Clean up the interval string: (1.6, 1.8] -> 1.60 - 1.80
                                def format_interval(interval_obj):
                                    left = interval_obj.left
                                    right = interval_obj.right
                                    return f"{left:.2f} - {right:.2f}"
                                
                                dist_df["区间范围"] = bin_counts.index.map(format_interval)
                                
                                # Calculate Percent
                                total = dist_df["记录数"].sum()
                                dist_df["占比 (%)"] = (dist_df["记录数"] / total * 100).map("{:.0f}%".format)
                                
                                # Sort by Range (implicitly done by bin_counts(sort=False) usually, but let's ensure)
                                # bin_counts index is IntervalIndex which sorts correctly.
                                
                                # Add visual bar
                                event_range = st.dataframe(
                                    dist_df[["区间范围", "记录数", "占比 (%)"]],
                                    use_container_width=True,
                                    hide_index=True,
                                    on_select="rerun",
                                    selection_mode=["multi-row"]
                                )
                                
                                # Handle Range Selection
                                selected_ranges = []
                                filter_range_label = ""
                                
                                if len(event_range.selection['rows']) > 0:
                                    sel_idxs = event_range.selection['rows']
                                    
                                    labels = []
                                    for idx in sel_idxs:
                                        label = dist_df.iloc[idx]["区间范围"]
                                        labels.append(label)
                                        try:
                                            parts = label.split(' - ')
                                            if len(parts) == 2:
                                                r_min = float(parts[0])
                                                r_max = float(parts[1])
                                                selected_ranges.append((r_min, r_max))
                                        except:
                                            pass
                                    
                                    if selected_ranges:
                                        filter_range_label = ", ".join(labels)
                                        st.info(f"👉 已根据选择的 **{len(selected_ranges)}** 个区间筛选下方的详细数据列表: {filter_range_label}")

                                # 4. Descriptive Stats Table (Existing)
                                stats_title = "#### 4. 基础统计概览"
                                if selected_ranges:
                                    stats_title += f" (筛选 {len(selected_ranges)} 个区间)"
                                st.markdown(stats_title)
                            
                            # Filter main df for this workshop
                            detail_df = df[df['workshop'] == selected_ws].copy()
                            # Ensure numeric again for filtering
                            detail_df[internal_metric] = pd.to_numeric(detail_df[internal_metric], errors='coerce')
                            
                            # 1. Calculate Total Daily Counts (Before Filter)
                            daily_totals = detail_df.groupby('inspect_date').size().rename('total_count')
                            
                            # Apply Range Filter if selected
                            if selected_ranges:
                                # Create a combined mask
                                mask = pd.Series(False, index=detail_df.index)
                                for (r_min, r_max) in selected_ranges:
                                    sub_mask = (detail_df[internal_metric] >= r_min) & (detail_df[internal_metric] <= r_max)
                                    mask = mask | sub_mask
                                
                                # Filter
                                detail_df = detail_df[mask]
                                    
                                # 2. Calculate Daily Range Counts (After Filter)
                                daily_range_counts = detail_df.groupby('inspect_date').size().rename('range_count')
                                
                                # 3. Merge and Compute Proportion
                                daily_stats = pd.concat([daily_totals, daily_range_counts], axis=1).fillna(0)
                                daily_stats['proportion'] = (daily_stats['range_count'] / daily_stats['total_count'] * 100).round(1)
                                daily_stats = daily_stats.sort_index(ascending=False) # Recent dates first
                                
                                # 4. Plot Daily Proportion Trend
                                st.markdown(f"##### 📅 所选区间 ({len(selected_ranges)}个) 的以每日占比趋势")
                                
                                fig_trend = px.bar(
                                    daily_stats.reset_index(), 
                                    x='inspect_date', 
                                    y='proportion',
                                    text='proportion',
                                    title=f"区间占比趋势 (合计)",
                                    labels={'proportion': '占比 (%)', 'inspect_date': '日期'},
                                    color_discrete_sequence=['#00CC96']
                                )
                                fig_trend.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
                                fig_trend.update_layout(height=350, yaxis_range=[0, 105], margin=dict(l=20, r=20, t=40, b=20))
                                st.plotly_chart(fig_trend, use_container_width=True)
                                    
                                # 5. Plot Interaction Analysis (Refined: Heatmap + Scatter)
                                st.markdown(f"##### 🔗 关联分析 (Correlation Analysis)")
                                
                                # Define columns for interaction
                                interaction_cols = ["total_acidity", "starch", "moisture"]
                                interaction_labels = {"total_acidity": "酸度", "starch": "淀粉", "moisture": "水分"}
                                
                                # Ensure columns exist and numeric
                                valid_cols = [c for c in interaction_cols if c in detail_df.columns]
                                for c in valid_cols:
                                    detail_df[c] = pd.to_numeric(detail_df[c], errors='coerce')
                                
                                if len(valid_cols) >= 2:
                                    c_heat, c_scat = st.columns([1, 1.5]) # Split layout
                                    
                                    # A. Correlation Heatmap
                                    with c_heat:
                                        corr_matrix = detail_df[valid_cols].corr()
                                        
                                        # Rename index/cols for display
                                        disp_corr = corr_matrix.rename(index=interaction_labels, columns=interaction_labels)
                                        
                                        fig_corr = px.imshow(
                                            disp_corr,
                                            text_auto=True,
                                            color_continuous_scale="RdBu_r",
                                            zmin=-1, zmax=1,
                                            title="相关系数热力图"
                                        )
                                        fig_corr.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
                                        st.plotly_chart(fig_corr, use_container_width=True)
                                            
                                        # B. Pairwise Scatter Plots (Tabs)
                                        with c_scat:
                                            import itertools
                                            pairs = list(itertools.combinations(valid_cols, 2))
                                            
                                            if pairs:
                                                tab_labels = [f"{interaction_labels[p[0]]} vs {interaction_labels[p[1]]}" for p in pairs]
                                                tabs = st.tabs(tab_labels)
                                                
                                                for i, (col_x, col_y) in enumerate(pairs):
                                                    with tabs[i]:
                                                        fig_scatter = px.scatter(
                                                            detail_df,
                                                            x=col_x,
                                                            y=col_y,
                                                            color=internal_metric, # Color by Context
                                                            title=f"{interaction_labels[col_x]} vs {interaction_labels[col_y]}",
                                                            labels=interaction_labels,
                                                            color_continuous_scale="Viridis",
                                                            trendline="ols" if len(detail_df) > 1 else None
                                                        )
                                                        fig_scatter.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
                                                        st.plotly_chart(fig_scatter, use_container_width=True)
                                            
                                        st.caption("ℹ️ **解读**: 左图为相关系数矩阵。右侧可通过标签页切换查看 **酸度、淀粉、水分** 两两之间的详细散点分布。")
                                    

                                    
                            detail_df = detail_df.sort_values(by='inspect_date', ascending=False)
                            
                            cols_to_show = ['inspect_date', 'team', 'pit_no', 'layer', 'total_acidity', 'starch', 'moisture', 'sugar', 'alcohol']
                            col_map = {
                                'inspect_date': '日期',
                                'team': '班组',
                                'pit_no': '窖号',
                                'layer': '层次',
                                'total_acidity': '酸度',
                                'starch': '淀粉',
                                'moisture': '水分',
                                'sugar': '糖分',
                                'alcohol': '酒精度'
                            }
                            final_cols = [c for c in cols_to_show if c in detail_df.columns]
                            detail_df = detail_df[final_cols].rename(columns=col_map)
                            
                            st.dataframe(detail_df, use_container_width=True, hide_index=True)
                    
                else:
                    st.info("所选车间无足够数据进行雷达图分析。")
    elif analysis_type == "窖池出池分析":
        from src.data.query import get_pit_data, get_unique_pit_values
        import plotly.express as px
        import plotly.graph_objects as go
        import datetime
        import pandas as pd
        import numpy as np
        
        st.write("## 窖池出池数据统计分析")
        
        # --- Filters ---
        st.sidebar.markdown("### 筛选条件")
        try:
            workshops = ["全部"] + get_unique_pit_values(db_url, "workshop")
            teams = ["全部"] + get_unique_pit_values(db_url, "team")
        except:
            workshops, teams = ["全部"], ["全部"]
            
        sel_ws = st.sidebar.selectbox("车间", workshops, key="pex_ws")
        sel_team = st.sidebar.selectbox("班组", teams, key="pex_team")
        
        today = datetime.date.today()
        # Default last 60 days to see trends
        start_date = st.sidebar.date_input("开始日期", today - datetime.timedelta(days=60), key="pex_start")
        end_date = st.sidebar.date_input("结束日期", today, key="pex_end")
        
        # --- Data Fetching ---
        with st.spinner("正在加载出池数据..."):
            df = get_pit_data(
                db_url,
                workshop=sel_ws,
                team=sel_team,
                type_val="出池", # Hardcode to Exit
                start_date=start_date,
                end_date=end_date,
                limit=None # Fetch all data
            )
            
            if not df.empty:
                # Ensure metrics are numeric
                metrics = ['total_acidity', 'starch', 'moisture', 'sugar', 'alcohol']
                metric_labels = {'total_acidity': '酸度', 'starch': '淀粉', 'moisture': '水分', 'sugar': '糖分', 'alcohol': '酒精度'}
                
                for m in metrics:
                   df[m] = pd.to_numeric(df[m], errors='coerce')

                # Data Cleaning (Exit specific logic if needed, currently no specific invalid ranges provided so we keep as is)
                # But removing NaNs is generally good for analysis
                # df = df.dropna(subset=metrics, how='all') 
            
        if df.empty:
            st.warning("未查询到符合条件的出池数据。请调整筛选条件。")
        else:
            st.write(f"共分析 **{len(df)}** 条出池记录")
            
            # --- 1. Key Metrics Cards ---
            st.subheader("1. 关键指标概览 (平均值)")
            
            # Calculate averages
            avgs = df[metrics].mean()
            
            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("平均酸度", f"{avgs['total_acidity']:.2f}", help="平均总酸")
            k2.metric("平均淀粉", f"{avgs['starch']:.2f}%")
            k3.metric("平均水分", f"{avgs['moisture']:.2f}%")
            k4.metric("平均糖分", f"{avgs['sugar']:.2f}")
            k5.metric("平均酒精度", f"{avgs['alcohol']:.1f}%")
            
            st.divider()
            
            # --- Common Workshop Selection for Comparison ---
            st.subheader("多车间对比设置 (Trend & Radar)")
            # Remove "全部" for multiselect options
            avail_ws_compare = [w for w in workshops if w != "全部"]
            # Default to global selection if valid, else top 2
            def_ws = [sel_ws] if sel_ws in avail_ws_compare else avail_ws_compare[:2] if len(avail_ws_compare)>=2 else avail_ws_compare
            
            selected_compare_ws = st.multiselect("选择要对比的车间", avail_ws_compare, default=def_ws, key="pex_compare_ws")
            
            if not selected_compare_ws:
                 st.info("请选择至少一个车间进行对比分析。")
            else:
                # --- 2. Radar Chart Analysis (Moved Up) ---
                st.subheader("2. 出池检验参数的中位数雷达图")
                st.caption("展示各车间在5项核心指标上的相对表现 (中位数统计 + 动态归一化)。")
                
                # Use the SAME selected workshops
                radar_df = df[df['workshop'].isin(selected_compare_ws)]
                
                # Coerce numeric
                for m in metrics:
                    # Work on a slice of df to calculate global max scope
                    df[m] = pd.to_numeric(df[m], errors='coerce').fillna(0.0)
                    radar_df[m] = df.loc[radar_df.index, m] # Sync logic
                
                # Calculate MEDIAN
                radar_stats = radar_df.groupby('workshop')[metrics].median().reset_index()
                
                # Calculate Global Max (Median) across ALL workshops
                all_ws_stats = df.groupby('workshop')[metrics].median()
                global_max = all_ws_stats.max()
                global_max = global_max.replace(0, 1) # Safety
                
                if not radar_stats.empty:
                    # Layout: 4 charts per row
                    rows = list(radar_stats.iterrows())
                    cols_per_row = 4
                    
                    for i in range(0, len(rows), cols_per_row):
                        cols = st.columns(cols_per_row)
                        for j in range(cols_per_row):
                            if i + j < len(rows):
                                idx, row = rows[i+j]
                                with cols[j]:
                                    ws_name = row['workshop']
                                    
                                    # Normalize for Plotting
                                    r_vals = [row[m] / global_max[m] for m in metrics]
                                    r_vals += [r_vals[0]]
                                    
                                    theta_vals = [metric_labels[m] for m in metrics]
                                    theta_vals += [theta_vals[0]]
                                    
                                    # Real values
                                    real_vals = [row[m] for m in metrics]
                                    real_vals += [real_vals[0]]
                                    
                                    # Display Key Metrics (Compact)
                                    m_kv = [f"<b>{metric_labels[m]}</b>: {row[m]:.2f}" for m in metrics]
                                    # Join with separator, maybe split lines if too long
                                    # 5 items is long for one line. Split 3/2
                                    line1 = " | ".join(m_kv[:3])
                                    line2 = " | ".join(m_kv[3:])
                                    
                                    st.markdown(f"""
                                    <div style="text-align: center; margin-bottom: 5px; font-size: 0.8em; color: #555;">
                                        {line1}<br>{line2}
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    fig = go.Figure()
                                    fig.add_trace(go.Scatterpolar(
                                        r=r_vals,
                                        theta=theta_vals,
                                        fill='toself',
                                        name=ws_name,
                                        line_color='#AB63FA' if j % 2 == 0 else '#FFA15A',
                                        hovertemplate="%{theta}: <b>%{customdata:.2f}</b><br>相对强度: %{r:.2f}",
                                        customdata=real_vals
                                    ))
                                    
                                    fig.update_layout(
                                        polar=dict(
                                            radialaxis=dict(visible=True, range=[0, 1.0])
                                        ),
                                        title=dict(text=f"{ws_name}", x=0.5),
                                        showlegend=False,
                                        height=350,
                                        margin=dict(t=50, b=30, l=40, r=40)
                                    )
                                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Compare Table (Enhanced Interactive Version)
                    st.divider()
                    st.markdown("#### 📊 车间出池主要指标对比表 (中位数)")
                    
                    # Sort workshops by custom order
                    def ws_sort_key(ws_name):
                        # Define the order priority (partial match logic)
                        order_list = [
                            "三车间", "四车间", "五车间", "六车间", 
                            "十车间东", "十车间西", 
                            "十一车间", "十二车间", "十三车间"
                        ]
                        
                        for idx, keyword in enumerate(order_list):
                            if keyword in ws_name:
                                return idx + 1 # 1-based index
                        
                        # Fallback for others
                        return 999
                    
                    radar_stats['sort_key'] = radar_stats['workshop'].apply(ws_sort_key)
                    radar_stats = radar_stats.sort_values(by=['sort_key', 'workshop'])
                    
                    # Format for table display
                    comp_df = radar_stats.copy()
                    
                    # Rename columns
                    rename_map = {"workshop": "车间"}
                    # metric_labels: {'total_acidity': '酸度', ...}
                    rename_map.update(metric_labels)
                    
                    comp_df = comp_df.rename(columns=rename_map)
                    
                    # Select display columns
                    display_cols = ["车间"] + list(metric_labels.values())
                    comp_df = comp_df[display_cols]
                    
                    # Apply Color Gradient
                    subset_cols = list(metric_labels.values())
                    
                    # Formatting
                    format_dict = {col: "{:.2f}" for col in subset_cols}
                    
                    event = st.dataframe(
                        comp_df.style
                        .background_gradient(subset=subset_cols, cmap="Greens")
                        .format(format_dict),
                        use_container_width=True,
                        hide_index=True,
                        on_select="rerun",
                        selection_mode=["single-row", "single-column"]
                    )
                    
                    # Handle Selection
                    sel_rows = event.selection.get('rows', [])
                    sel_cols = event.selection.get('columns', [])
                    
                    # --- 3. Trend Analysis (Multi-Workshop) ---
                    st.divider()
                    
                    with st.expander("3. 每日平均指标趋势 (按车间对比)", expanded=True):
                        # Fetch data for selected workshops
                        trend_df_multi = get_pit_data(
                            db_url,
                            workshop=selected_compare_ws,
                            type_val="出池",
                            start_date=start_date,
                            end_date=end_date,
                            limit=None
                        )
                        
                        if not trend_df_multi.empty:
                            for m in metrics:
                                trend_df_multi[m] = pd.to_numeric(trend_df_multi[m], errors='coerce')
                            
                            # Group by Date and Workshop
                            daily_grp = trend_df_multi.groupby(['inspect_date', 'workshop'])[metrics].mean().reset_index()
                            daily_grp = daily_grp.sort_values('inspect_date')
                            
                            # Generate charts for all 5 metrics
                            for m in metrics:
                                fig = px.line(
                                    daily_grp, x='inspect_date', y=m, color='workshop',
                                    title=f"各车间{metric_labels[m]}日均值趋势", markers=True
                                )
                                # Compact layout: Reduced height, tighter margins
                                fig.update_layout(
                                    height=200, 
                                    xaxis_title=None, 
                                    yaxis_title=metric_labels[m],
                                    margin=dict(l=10, r=10, t=30, b=10),
                                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                                )
                                st.plotly_chart(fig, use_container_width=True)
                            
                        else:
                            st.warning("所选车间在指定日期范围内无有效数据。")

                    # Drill-down Analysis (If a row is selected in the Comparison Table)
                    if len(sel_rows) > 0:
                        selected_row_index = sel_rows[0]
                        selected_ws = comp_df.iloc[selected_row_index]["车间"]
                        
                        # Check if a specific metric column was selected
                        selected_metric_label = sel_cols[0] if len(sel_cols) > 0 else None
                        
                        # Reverse map label to internal column name
                        # metric_labels e.g. {'total_acidity': '酸度', ...}
                        # Invert it
                        col_name_map = {v: k for k, v in metric_labels.items()}
                        
                        internal_metric = col_name_map.get(selected_metric_label)
                        
                        if internal_metric:
                            # --- Single Metric Deep Dive ---
                            st.divider()
                            st.markdown(f"### 🔍 {selected_ws} - {selected_metric_label} 详细分析")
                            
                            # Filter data
                            detail_df = df[df['workshop'] == selected_ws].copy()
                            # Ensure numeric
                            detail_df[internal_metric] = pd.to_numeric(detail_df[internal_metric], errors='coerce')
                            detail_df = detail_df.dropna(subset=[internal_metric])
                            
                            if not detail_df.empty:
                                # Layout: Stats | Histogram | Trend
                                
                                # 1. Stats
                                series = detail_df[internal_metric]
                                stats_vals = series.describe()
                                
                                st.markdown("#### 1. 统计概览")
                                c1, c2, c3, c4 = st.columns(4)
                                c1.metric("样本数", int(stats_vals['count']))
                                c2.metric("平均值", f"{stats_vals['mean']:.2f}")
                                c3.metric("中位数", f"{stats_vals['50%']:.2f}")
                                c4.metric("标准差", f"{stats_vals['std']:.2f}")
                                
                                c5, c6, c7, c8 = st.columns(4)
                                c5.metric("最小值", f"{stats_vals['min']:.2f}")
                                c6.metric("25%分位", f"{stats_vals['25%']:.2f}")
                                c7.metric("75%分位", f"{stats_vals['75%']:.2f}")
                                c8.metric("最大值", f"{stats_vals['max']:.2f}")
                                
                                # Layout: Stats | SPC Charts
                                with st.expander("1. 过程能力与分布分析 (Process Capability & SPC)", expanded=True):
                                
                                    import scipy.stats as stats
                                    import numpy as np
                                    
                                    # Process Capability Logic
                                    mu, std = stats.norm.fit(detail_df[internal_metric])
                                    
                                    # Get Global Specs from DB
                                    from src.data.specs import get_spec_dict
                                    spec_dict = get_spec_dict(db_url)
                                    
                                    # Default Fallback (Mu +/- 4 Std)
                                    def_lsl = float(mu - 4*std)
                                    def_usl = float(mu + 4*std)
                                    
                                    # Key format: "exit_{metric_col}"
                                    db_key = f"exit_{internal_metric}"
                                    
                                    if db_key in spec_dict:
                                        lsl_input, usl_input = spec_dict[db_key]
                                    else:
                                        lsl_input, usl_input = def_lsl, def_usl

                                    # Calculate Indices
                                    if std > 0:
                                        Cp = (usl_input - lsl_input) / (6 * std)
                                        Cpu = (usl_input - mu) / (3 * std)
                                        Cpl = (mu - lsl_input) / (3 * std)
                                        Cpk = min(Cpu, Cpl)
                                    else:
                                        Cp, Cpk = 0, 0

                                    # Display Metrics
                                    spc_c1, spc_c2, spc_c3, spc_c4 = st.columns(4)
                                    spc_c1.metric("规格下限 (LSL)", f"{lsl_input:.2f}")
                                    spc_c2.metric("规格上限 (USL)", f"{usl_input:.2f}")
                                    spc_c3.metric("Cp (过程能力)", f"{Cp:.3f}")
                                    spc_c4.metric("Cpk (过程绩效)", f"{Cpk:.3f}")

                                    c_dist, c_qq, c_box = st.columns(3)
                                    CHART_HEIGHT = 450
                                    
                                    # --- Chart 1: Distribution ---
                                    with c_dist:
                                        fig_dist = px.histogram(
                                            detail_df, x=internal_metric, nbins=30,
                                            title=f"分布拟合 (μ={mu:.2f}, σ={std:.2f})",
                                            labels={internal_metric: selected_metric_label},
                                            color_discrete_sequence=['#636EFA'],
                                            opacity=0.6,
                                            histnorm='probability density'
                                        )
                                        
                                        # Add Specification Lines
                                        fig_dist.add_vline(x=lsl_input, line_width=2, line_dash="dash", line_color="red", annotation_text="LSL")
                                        fig_dist.add_vline(x=usl_input, line_width=2, line_dash="dash", line_color="red", annotation_text="USL")
                                        

                                        
                                        x_range = np.linspace(detail_df[internal_metric].min(), detail_df[internal_metric].max(), 100)
                                        pdf = stats.norm.pdf(x_range, mu, std)
                                        fig_dist.add_trace(go.Scatter(
                                            x=x_range, y=pdf, 
                                            mode='lines', name='实际正态拟合',
                                            line=dict(color='red', width=2)
                                        ))
                                        
                                        fig_dist.update_layout(
                                            height=CHART_HEIGHT, 
                                            showlegend=True, 
                                            margin=dict(l=20, r=20, t=40, b=20),
                                            xaxis_title=selected_metric_label,
                                            yaxis_title="概率密度"
                                        )
                                        st.plotly_chart(fig_dist, use_container_width=True)
                                    
                                    # --- Chart 2: Q-Q Plot ---
                                    with c_qq:
                                        sorted_data = np.sort(detail_df[internal_metric])
                                        theoretical_q = stats.probplot(detail_df[internal_metric], dist="norm", plot=None)[0][0]
                                        
                                        fig_qq = go.Figure()
                                        fig_qq.add_trace(go.Scatter(
                                            x=theoretical_q, y=sorted_data,
                                            mode='markers', name='实测数据',
                                            marker=dict(color='#00CC96')
                                        ))
                                        
                                        min_q, max_q = min(theoretical_q), max(theoretical_q)
                                        fig_qq.add_trace(go.Scatter(
                                            x=[min_q, max_q],
                                            y=[min_q * std + mu, max_q * std + mu],
                                            mode='lines', name='参考线',
                                            line=dict(color='red', dash='dash')
                                        ))
                                        
                                        fig_qq.update_layout(
                                            title=f"Q-Q 图 (正态性检验)",
                                            xaxis_title="理论分位数",
                                            yaxis_title="观测值",
                                            height=CHART_HEIGHT,
                                            margin=dict(l=20, r=20, t=40, b=20),
                                            legend=dict(x=0.02, y=0.98)
                                        )
                                        st.plotly_chart(fig_qq, use_container_width=True)
                                    
                                    # --- Chart 3: Box Plot ---
                                    with c_box:
                                        fig_box = px.box(
                                            detail_df, y=internal_metric,
                                            title=f"箱线图 (异常值检测)",
                                            labels={internal_metric: selected_metric_label},
                                            color_discrete_sequence=['#ff7f0e'],
                                            points="all" 
                                        )
                                        fig_box.update_layout(
                                            height=CHART_HEIGHT, 
                                            margin=dict(l=20, r=20, t=40, b=20),
                                            yaxis_title=selected_metric_label
                                        )
                                        st.plotly_chart(fig_box, use_container_width=True)

                                # Outliers (IQR Method)
                                Q1 = detail_df[internal_metric].quantile(0.25)
                                Q3 = detail_df[internal_metric].quantile(0.75)
                                IQR = Q3 - Q1
                                lower_bound = Q1 - 1.5 * IQR
                                upper_bound = Q3 + 1.5 * IQR
                                outliers = detail_df[(detail_df[internal_metric] < lower_bound) | (detail_df[internal_metric] > upper_bound)]
                                
                                # --- Box Plot Stats & Outliers ---
                                st.markdown("#### 2. 箱线图核心统计量 & 异常值")
                                
                                box_stats = {
                                    "统计量": ["最小值", "Q1", "中位数", "Q3", "最大值", "IQR", "下边缘", "上边缘"],
                                    "数值": [stats_vals['min'], Q1, stats_vals['50%'], Q3, stats_vals['max'], IQR, lower_bound, upper_bound]
                                }
                                st.dataframe(pd.DataFrame(box_stats).style.format({"数值": "{:.2f}"}), use_container_width=True, hide_index=True)
                                
                                if not outliers.empty:
                                    st.markdown(f"**🚨 异常值 ({len(outliers)}条)**")
                                    out_cols = ['inspect_date', 'team', 'pit_no', 'layer'] + metrics
                                    out_cols = [c for c in out_cols if c in detail_df.columns]
                                    st.dataframe(outliers[out_cols], use_container_width=True, hide_index=True)

                                # --- 3. Range Distribution ---
                                st.markdown("#### 3. 数据分布区间占比")
                                range_series = detail_df[internal_metric]
                                n_bins = 8
                                bin_counts = range_series.value_counts(bins=n_bins, sort=False)
                                dist_df = pd.DataFrame({"区间范围": bin_counts.index.astype(str), "记录数": bin_counts.values})
                                
                                def fmt_iv(iv): return f"{iv.left:.2f} - {iv.right:.2f}"
                                dist_df["区间范围"] = bin_counts.index.map(fmt_iv)
                                dist_df["占比"] = (dist_df["记录数"] / dist_df["记录数"].sum() * 100).map("{:.1f}%".format)
                                
                                # Interactive Table
                                event_range = st.dataframe(
                                    dist_df, 
                                    use_container_width=True, 
                                    hide_index=True,
                                    on_select="rerun",
                                    selection_mode=["multi-row"]
                                )
                                
                                # Handle Selection
                                sel_r_rows = event_range.selection.get('rows', [])
                                if sel_r_rows:
                                    # Parse selected ranges
                                    selected_ranges = []
                                    sel_labels = []
                                    
                                    # Use the exact interval from bin_counts index to avoid precision issues
                                    # sel_r_rows contains indices relative to the original dataframe (0-based)
                                    # which corresponds 1:1 with bin_counts.index
                                    for r_idx in sel_r_rows:
                                        if r_idx < len(bin_counts):
                                            interval = bin_counts.index[r_idx]
                                            selected_ranges.append((interval.left, interval.right))
                                            
                                            # Label using the displayed string for feedback
                                            sel_labels.append(dist_df.iloc[r_idx]["区间范围"])
                                    
                                    if selected_ranges:
                                        st.info(f"👉 已根据选择的 **{len(selected_ranges)}** 个区间筛选数据: {', '.join(sel_labels)}")
                                        
                                        # Filter detail_df
                                        mask = pd.Series(False, index=detail_df.index)
                                        for (rmin, rmax) in selected_ranges:
                                            # Use strictly greater than left (unless it's the very first bin which might include min?)
                                            # pd.cut defaults to (a, b].
                                            # Typically: val > rmin and val <= rmax
                                            # BUT for the very first bin, it usually includes the left edge if include_lowest=True.
                                            # simplify to use inclusive for now to catch edges, or use > and <=
                                            
                                            # pd.value_counts(bins=...) uses cut. Default right=True (a, b].
                                            # If we use >= rmin, we might overlap?
                                            # Ideally we replicate cut logic: > left and <= right.
                                            # However, floating point precision might require tolerance.
                                            # Let's use inclusive bounds to be safe for user expectations.
                                            mask |= (detail_df[internal_metric] >= rmin) & (detail_df[internal_metric] <= rmax)
                                        
                                        filtered_detail = detail_df[mask].copy()
                                        
                                        if not filtered_detail.empty:
                                            # 1. Split Charts: Daily Count & Proportion
                                            st.markdown(f"##### 📊 {selected_metric_label} (所选区间) 每日趋势分析")
                                            
                                            # Calculation
                                            # A. Filtered Count (Numerator)
                                            daily_count = filtered_detail.groupby('inspect_date').size().reset_index(name='count')
                                            
                                            # B. Total Count for Workshop (Denominator)
                                            daily_total = detail_df.groupby('inspect_date').size().reset_index(name='total')
                                            
                                            # C. Merge & Calculate Ratio
                                            merged_daily = pd.merge(daily_count, daily_total, on='inspect_date', how='left')
                                            merged_daily['ratio'] = (merged_daily['count'] / merged_daily['total']) * 100
                                            merged_daily = merged_daily.sort_values('inspect_date')
                                            
                                            # Chart 1: Daily Count
                                            fig_count = px.line(
                                                merged_daily, x='inspect_date', y='count',
                                                title=f"A. 每日出池数量 (所选区间)",
                                                labels={'count': "数量", 'inspect_date': "日期"},
                                                markers=True,
                                                text='count'
                                            )
                                            fig_count.update_traces(textposition='top center', line_color='#636EFA')
                                            fig_count.update_layout(height=350, margin=dict(l=20, r=20, t=40, b=20))
                                            st.plotly_chart(fig_count, use_container_width=True)
                                            
                                            st.divider()
                                            
                                            # Chart 2: Daily Proportion
                                            fig_prop = px.line(
                                                merged_daily, x='inspect_date', y='ratio',
                                                title=f"B. 每日占比 (%) (所选区间)",
                                                labels={'ratio': "占比 (%)", 'inspect_date': "日期"},
                                                markers=True,
                                                text='ratio' 
                                            )
                                            fig_prop.update_traces(
                                                texttemplate='%{y:.1f}%', textposition='top center', 
                                                line_color='#EF553B', line_dash='dot'
                                            )
                                            fig_prop.update_layout(height=350, margin=dict(l=20, r=20, t=40, b=20))
                                            st.plotly_chart(fig_prop, use_container_width=True)
                                            
                                            # 2. Detailed Record Table
                                            st.markdown(f"##### 📝 {selected_metric_label} (所选区间) 详细记录")
                                            cols_disp = ['inspect_date', 'team', 'pit_no', 'layer'] + metrics
                                            cols_disp = [c for c in cols_disp if c in filtered_detail.columns]
                                            
                                            dt_map_drill = {'inspect_date': '日期', 'team': '班组', 'pit_no': '窖号', 'layer': '层次'}
                                            dt_map_drill.update(metric_labels)
                                            
                                            disp_drill = filtered_detail[cols_disp].sort_values('inspect_date', ascending=False).rename(columns=dt_map_drill)
                                            st.dataframe(disp_drill, use_container_width=True, hide_index=True)
                                        else:
                                            st.warning("所选区间无数据。")
                                
                                # --- 4. Correlation ---
                                st.markdown("#### 4. 关联分析")
                                corr_cols = [m for m in metrics if m in detail_df.columns]
                                if len(corr_cols) > 1:
                                    corr_mat = detail_df[corr_cols].corr()
                                    
                                    # Rename
                                    renamed_corr = corr_mat.rename(index=metric_labels, columns=metric_labels)
                                    
                                    fig_c = px.imshow(
                                        renamed_corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                                        title=f"相关性热力图"
                                    )
                                    fig_c.update_layout(height=400)
                                    st.plotly_chart(fig_c, use_container_width=True)
                else:
                    st.info("所选车间无足够数据进行雷达图分析。")

                st.divider()

            # Data Table
            st.divider()
            
            # Preparation for Data Table
            # Filter main df for this workshop (was previously done in Range Analysis)
            detail_df = df[df['workshop'] == sel_ws].copy()
            
            if not detail_df.empty:
                st.markdown(f"#### 📝 {sel_ws} 出池详细数据列表")
                cols_show = ['inspect_date', 'team', 'pit_no', 'layer'] + metrics
                cols_show = [c for c in cols_show if c in detail_df.columns]
                
                # Rename
                dt_map = {'inspect_date': '日期', 'team': '班组', 'pit_no': '窖号', 'layer': '层次'}
                dt_map.update(metric_labels)
                
                disp_data = detail_df[cols_show].sort_values('inspect_date', ascending=False).rename(columns=dt_map)
                st.dataframe(disp_data, use_container_width=True)
            else:
                 st.info(f"{sel_ws} 暂无详细数据。")

    elif analysis_type == "质量数据分析":

        from src.data.query import get_quality_data, get_unique_quality_values
        import pandas as pd
        import datetime
        
        st.write("## 质量/品评数据分析")
        
        # --- Constants ---
        KNOWN_NEGATIVE_TERMS = [
            '异香', '泥臭味', '稍有泥臭味', '稍有糟香味', '糟香味', '馊香', '香气小', 
            '香气缺陷:尾味', '香气缺陷:异香', '香气缺陷:泥臭味', '香气缺陷:焦糊味', 
            '香气缺陷:生料味', '香气缺陷:稍带尾味', '香气缺陷:稍带焦糊味', '香气缺陷:稍带麸味', 
            '香气缺陷:稍带黄水味', '香气缺陷:稍有泥臭味', '香气缺陷:稍有焦糊味', 
            '香气缺陷:稍有生料味', '香气缺陷:稍有糟香味', '香气缺陷:稍有糠壳味', 
            '香气缺陷:糟香味', '香气缺陷:糠壳味', '香气缺陷:馊香', '香气缺陷:香气小', 
            '香气缺陷:麸味', '香气缺陷:黄水味', '尾味', '杂', '欠净', '涩', '淡薄', 
            '焦糊味', '燥辣', '爽净:欠爽净', '生料味', '稍带尾味', '稍带焦糊味', 
            '稍带生料味', '稍带糠壳味', '稍带黄水味', '稍有焦糊味', '稍有生料味', 
            '稍有糠壳味', '稍杂', '稍欠净', '稍涩', '稍苦', '糠壳味', '苦', 
            '酒体:酒体欠协调', '酒体缺陷:尾味', '酒体缺陷:杂', '酒体缺陷:欠净', 
            '酒体缺陷:涩', '酒体缺陷:淡薄', '酒体缺陷:焦糊味', '酒体缺陷:燥辣', 
            '酒体缺陷:生料味', '酒体缺陷:稍带尾味', '酒体缺陷:稍带焦糊味', 
            '酒体缺陷:稍带生料味', '酒体缺陷:稍带糠壳味', '酒体缺陷:稍杂', 
            '酒体缺陷:稍欠净', '酒体缺陷:稍涩', '酒体缺陷:稍苦', '酒体缺陷:糠壳味', 
            '酒体缺陷:苦', '酒体缺陷:酸', '酸', '黄水味'
        ]
        
        # --- Filters ---
        st.sidebar.markdown("### 筛选条件")
        today = datetime.date.today()
        start_date = st.sidebar.date_input("开始日期", datetime.date(2025, 9, 1), key="qa_start")
        end_date = st.sidebar.date_input("结束日期", datetime.date(2025, 12, 14), key="qa_end")
        
        try:
             workshops = ["全部"] + get_unique_quality_values(db_url, "workshop")
             ranks = ["全部"] + get_unique_quality_values(db_url, "rank")
        except:
             workshops = ["全部"]
             ranks = ["全部"]
             
        sel_ws = st.sidebar.multiselect("车间 (多选)", workshops, default=["全部"], key="qa_ws_multi")
        sel_rank = st.sidebar.multiselect("原酒等级 (多选)", ranks, default=["全部"], key="qa_rank_multi")
        
        # Handle "全部" logic: if "全部" in list or list empty, treat as None/All
        p_ws = None if not sel_ws or "全部" in sel_ws else sel_ws
        p_rank = None if not sel_rank or "全部" in sel_rank else sel_rank

        # --- Data Fetching ---
        with st.spinner("正在加载品评数据..."):
            df = get_quality_data(
                db_url,
                workshop=p_ws,
                rank=p_rank,
                start_date=start_date,
                end_date=end_date,
                limit=None
            )
        
        if df.empty:
            st.warning("未查询到符合条件的品评数据。")
        else:
            st.write(f"共分析 **{len(df)}** 条品评记录")
            st.divider()
            
            # --- Downgrade Analysis ---
            st.subheader("📉 原酒降级分析 (按初始等级)")
            st.info("说明: 当原酒的 **最终定级 (Rating)** 与 **初始级别 (Rank)** 不一致时，被视为发生降级或等级变动。")
            
            # Ensure columns exist
            if 'rank' in df.columns and 'rating' in df.columns:
                # fillna to avoid comparison errors
                df['rank'] = df['rank'].fillna('Unknown')
                df['rating'] = df['rating'].fillna('Unknown')
                
                # Logic: Inconsistent = Downgrade
                df['is_downgrade'] = df['rank'] != df['rating']
                
                # Pivot / GroupBy
                # Group by Workshop and Initial Rank
                stats_df = df.groupby(['workshop', 'rank']).agg(
                    total_count=('id', 'count'),
                    downgrade_count=('is_downgrade', 'sum')
                ).reset_index()
                
                # Calculate Ratio
                stats_df['downgrade_ratio'] = stats_df['downgrade_count'] / stats_df['total_count']
                
                # Rename for Display
                stats_df = stats_df.rename(columns={
                    'workshop': '车间',
                    'rank': '初始级别',
                    'total_count': '检验批次',
                    'downgrade_count': '降级/变动批次',
                    'downgrade_ratio': '变动比例'
                })
                
                # Pivot: Row=Rank, Col=Workshop, Values=Metrics
                # 1. Pivot
                stats_pivot = stats_df.pivot(
                    index='初始级别', 
                    columns='车间', 
                    values=['检验批次', '降级/变动批次', '变动比例']
                )
                
                # 2. Swap levels to have Workshop as top level
                stats_pivot.columns = stats_pivot.columns.swaplevel(0, 1)
                stats_pivot = stats_pivot.sort_index(axis=1)
                
                # 3. Fill NaN
                stats_pivot = stats_pivot.fillna(0)
                
                # 4. Style
                # Need to identify ratio columns for formatting
                # Columns are now (Workshop, Metric)
                
                # Helper to format
                # We can construct specific format dict if needed, or use Pandas Styler
                # Identify columns for styling
                ratio_cols = [c for c in stats_pivot.columns if c[1] == '变动比例']
                count_cols = [c for c in stats_pivot.columns if c[1] in ['检验批次', '降级/变动批次']]
                
                st.dataframe(
                    stats_pivot.style
                        .format("{:.0f}", subset=count_cols)
                        .format("{:.2%}", subset=ratio_cols)
                        .background_gradient(subset=ratio_cols, cmap='Reds', axis=None),
                    use_container_width=True
                )
                
                st.divider()
                st.subheader("📊 可视化分析")
                
                import plotly.express as px
                
                tab1, tab2 = st.tabs(["变动比例热力图", "变动比例对比图"])
                
                with tab1:
                    # Heatmap: Workshop vs Rank -> Ratio
                    # Need to pivot for imshow or use density_heatmap (but density aggregates). 
                    # Scatter is also ok, but Heatmap is requested style usually.
                    # Best: px.density_heatmap is for counts. We have pre-calculated ratio.
                    # Use px.imshow after pivoting.
                    pivot_df = stats_df.pivot(index='初始级别', columns='车间', values='变动比例').fillna(0)
                    fig_heat = px.imshow(
                        pivot_df,
                        labels=dict(x="车间", y="初始级别", color="变动比例"),
                        x=pivot_df.columns,
                        y=pivot_df.index,
                        text_auto='.2%',
                        color_continuous_scale='Reds',
                        aspect="auto"
                    )
                    fig_heat.update_layout(title="各车间/等级降级比例热力图")
                    st.plotly_chart(fig_heat, use_container_width=True)
                    
                with tab2:
                    # Grouped Bar Chart
                    fig_bar = px.bar(
                        stats_df,
                        x="车间",
                        y="变动比例",
                        color="初始级别",
                        barmode="group",
                        text_auto='.1%',
                        title="各车间分等级降级比例对比",
                        hover_data=["检验批次", "降级/变动批次"]
                    )
                    st.plotly_chart(fig_bar, use_container_width=True)

                st.divider()
                st.subheader("📋 降级评语高频词分析")
                
                if 'comments' in df.columns:
                    # Filter for downgrades only
                    downgrade_df = df[df['is_downgrade']].copy()
                    
                    if not downgrade_df.empty:
                        # Normalize separators: Chinese semi-colon/comma to English semi-colon
                        downgrade_df['comments'] = downgrade_df['comments'].astype(str).str.replace('；', ';').str.replace(',', ';').str.replace('，', ';')
                        
                        # Split into list
                        downgrade_df['comment_list'] = downgrade_df['comments'].str.split(';')
                        
                        # Explode (one row per comment term)
                        exploded_df = downgrade_df.explode('comment_list')
                        
                        # Clean terms
                        exploded_df['comment_term'] = exploded_df['comment_list'].str.strip()
                        
                        # Filter out empty strings and keep ONLY Known Negative Terms
                        exploded_df = exploded_df[
                             (exploded_df['comment_term'] != '') & 
                             (exploded_df['comment_term'] != 'nan') &
                             (exploded_df['comment_term'] != 'None') &
                             (exploded_df['comment_term'].isin(KNOWN_NEGATIVE_TERMS))
                        ]
                        
                        st.info(f"⚠️ 注意: 仅统计在 '已知负面词库' ({len(KNOWN_NEGATIVE_TERMS)}个) 中出现的评语。")
                        
                        if not exploded_df.empty:
                            # Count Frequencies
                            term_counts = exploded_df.groupby(['workshop', 'rank', 'comment_term']).size().reset_index(name='frequency')
                            
                            # Rename for display
                            term_counts = term_counts.rename(columns={
                                'workshop': '车间',
                                'rank': '初始级别',
                                'comment_term': '评语关键词',
                                'frequency': '出现次数'
                            })
                            
                            # Sort: Workshop -> Rank -> Frequency DESC
                            term_counts = term_counts.sort_values(by=['车间', '初始级别', '出现次数'], ascending=[True, True, False])
                            
                            st.write(f"共提取到 **{len(term_counts)}** 个负面评语组合 (已聚合展示)。")
                            
                            # Aggregate for Display: "Term(Count) ..."
                            summary_rows = []
                            # Group by Workshop, Rank
                            # term_counts is already sorted by Freq DESC
                            for (ws, rank), group in term_counts.groupby(['车间', '初始级别']):
                                # Take top 5 terms only
                                top_group = group.sort_values(by='出现次数', ascending=False).head(5)
                                # Join terms with punctuation
                                terms_display = "、".join([f"{row['评语关键词']}({row['出现次数']}次)" for _, row in top_group.iterrows()])
                                
                                # Lookup Stats from stats_df (Calculated earlier)
                                # stats_df columns: 车间, 初始级别, 检验批次, 降级/变动批次, 变动比例
                                stats_row = stats_df[(stats_df['车间'] == ws) & (stats_df['初始级别'] == rank)]
                                
                                ratio_display = "-"
                                if not stats_row.empty:
                                    total = stats_row.iloc[0]['检验批次']
                                    downgrade = stats_row.iloc[0]['降级/变动批次']
                                    ratio = stats_row.iloc[0]['变动比例']
                                    # Format: 15%(30/200)
                                    ratio_display = f"{int(ratio * 100)}%({downgrade}/{total})"
                                
                                summary_rows.append({
                                    '车间': ws, 
                                    '初始级别': rank,
                                    '降级比例': ratio_display,
                                    '高频负面评语 (Top 5)': terms_display
                                })
                            
                            summary_df = pd.DataFrame(summary_rows)
                            
                            summary_df = pd.DataFrame(summary_rows)
                            
                            summary_df = pd.DataFrame(summary_rows)
                            
                            # Define Detail Render Function (Not a Dialog, to support older Streamlit)
                            def render_downgrade_details(ws, rank):
                                st.markdown(f"### 🔍 {ws} - {rank} 降级趋势 (7天周期)")
                                
                                # Filter Data
                                mask = (df['workshop'] == ws) & (df['rank'] == rank)
                                detail_df = df[mask].copy()
                                
                                if not detail_df.empty:
                                    detail_df['date'] = pd.to_datetime(detail_df['inspect_date'])
                                    detail_df['is_downgrade_int'] = detail_df['is_downgrade'].astype(int)
                                    
                                    # Resample 7D
                                    resampled = detail_df.set_index('date').resample('7D').agg({
                                        'is_downgrade_int': ['sum', 'count']
                                    })
                                    resampled.columns = ['downgrade_count', 'total_count']
                                    resampled = resampled.reset_index()
                                    resampled['ratio'] = (resampled['downgrade_count'] / resampled['total_count'] * 100)
                                    # Fill NaNs (0/0 cases) with 0
                                    resampled['ratio'] = resampled['ratio'].fillna(0).round(0)
                                    
                                    # Plot
                                    import plotly.graph_objects as go
                                    from plotly.subplots import make_subplots
                                    
                                    fig = make_subplots(specs=[[{"secondary_y": True}]])
                                    
                                    # Bar: Count
                                    fig.add_trace(
                                        go.Bar(
                                            x=resampled['date'], y=resampled['downgrade_count'],
                                            name="降级次数", marker_color='#1f77b4',
                                            text=resampled['downgrade_count'], textposition='auto'
                                        ),
                                        secondary_y=False
                                    )
                                    
                                    # Line: Ratio
                                    fig.add_trace(
                                        go.Scatter(
                                            x=resampled['date'], y=resampled['ratio'],
                                            name="降级比例(%)", mode='lines+markers+text',
                                            line=dict(color='#ff7f0e', width=3),
                                            text=resampled['ratio'].apply(lambda x: f"{int(x)}%"),
                                            textposition='top center'
                                        ),
                                        secondary_y=True
                                    )
                                    
                                    fig.update_layout(
                                        title=f"详细趋势分析 (每7天聚合)",
                                        xaxis_title="日期",
                                        yaxis_title="降级次数",
                                        yaxis2_title="降级比例 (%)",
                                        hovermode="x unified",
                                        bargap=0.3
                                    )
                                    # Y-axis range for Ratio roughly 0-100 or auto
                                    fig.update_yaxes(range=[0, 100], secondary_y=True)
                                    
                                    st.plotly_chart(fig, use_container_width=True)
                                    
                                    # --- Detailed Data Table ---
                                    st.markdown("#### 📄 降级批次详细记录")
                                    
                                    # Filter for Downgrades only
                                    raw_downgrades = detail_df[detail_df['is_downgrade']].copy()
                                    
                                    if not raw_downgrades.empty:
                                        # Define columns to display (if they exist)
                                        cols_map = {
                                            'inspect_date': '检验日期',
                                            'batch': '批次号',
                                            'lid': '甑号',
                                            'rank': '初始级别',
                                            'comments': '评语'
                                        }
                                        # Select only existing columns
                                        available_cols = [c for c in cols_map.keys() if c in raw_downgrades.columns]
                                        
                                        display_table = raw_downgrades[available_cols].rename(columns=cols_map)
                                        
                                        # Sort by Date DESC
                                        if '检验日期' in display_table.columns:
                                            display_table = display_table.sort_values(by='检验日期', ascending=False)
                                            
                                        st.dataframe(
                                            display_table,
                                            use_container_width=True,
                                            hide_index=True
                                        )
                                    else:
                                        st.info("该分类下暂无具体的降级记录详情。")
                                else:
                                    st.warning("该分类下无详细数据。")

                            st.caption("👇 点击表格行，下方将显示详细趋势图")
                            
                            event = st.dataframe(
                                summary_df,
                                use_container_width=True,
                                hide_index=True,
                                on_select="rerun",
                                selection_mode="single-row",
                                column_config={
                                    "车间": st.column_config.TextColumn("车间", width=150),
                                    "初始级别": st.column_config.TextColumn("初始级别", width=100),
                                    "降级比例": st.column_config.TextColumn("降级比例", width=100),
                                    "高频负面评语 (Top 5)": st.column_config.TextColumn("高频负面评语 (Top 5)", width=700)
                                }
                            )
                            
                            if len(event.selection.rows) > 0:
                                idx = event.selection.rows[0]
                                row = summary_df.iloc[idx]
                                with st.expander("📉 选中项详情分析", expanded=True):
                                    render_downgrade_details(row['车间'], row['初始级别'])
                            
                            st.divider()
                            st.subheader("🧠 AI 智能评语分析")
                            
                            if st.button("🤖 启动本地AI深度分析", type="primary"):
                                with st.spinner("AI 正在分析各车间的感官缺陷数据，请稍候..."):
                                    import re
                                    # Prepare Data Context
                                    # Group by Workshop AND Rank
                                    # Use top 15 terms per group for context
                                    top_terms_context = []
                                    # Group by Workshop, Rank
                                    # We can iterate the sorted term_counts
                                    grouped = term_counts.groupby(['车间', '初始级别'])
                                    
                                    for (ws, rank), group in grouped:
                                        # Get top 15 terms string: "term(count)"
                                        # Sort just in case
                                        group = group.sort_values(by='出现次数', ascending=False).head(15)
                                        terms_str = ", ".join([f"{row['评语关键词']}({row['出现次数']})" for _, row in group.iterrows()])
                                        top_terms_context.append(f"【车间: {ws}, 等级: {rank}】: {terms_str}")
                                    
                                    context_text = "\n".join(top_terms_context)
                                    
                                    system_prompt = f"""
                                    你是一位专业的白酒感官分析师。
                                    以下是各车间、各等级原酒在降级批次中出现频率最高的**负面感官评语**统计数据。
                                    
                                    任务要求：
                                    1. **归纳缺陷**: 请分析各车间主要存在的感官质量缺陷是什么 (如泥臭、焦糊、异杂味等)。
                                    2. **等级差异**: 指出不同等级原酒的典型缺陷差异。
                                    3. **趋势对比**: 比较不同车间之间的问题严重程度。
                                    4. **已知负面词库**: {", ".join(KNOWN_NEGATIVE_TERMS)} (参考)
                                    
                                    输出格式要求：
                                    - 分维度（车间/等级）进行简练总结。
                                    - 不要提供工艺改进建议，仅进行数据事实的陈述和对比。
                                    - 使用 Markdown 格式。
                                    """
                                    
                                    try:
                                        from src.utils.ai_client import call_ai_analysis
                                        analysis_result = call_ai_analysis(context_text, system_prompt)
                                        cleaned_result = re.sub(r'<think>.*?</think>', '', analysis_result, flags=re.DOTALL).strip()
                                        st.markdown(cleaned_result)
                                    except ImportError:
                                        st.error("无法加载 AI 客户端模块。")
                                    except Exception as e:
                                        st.error(f"分析出错: {e}")
                            st.divider()
                            st.subheader("🛑 负面评语挖掘 (全量词典)")
                            st.info("AI 将扫描数据库中所有历史评语，自动识别并列出表示负面感官体验的词汇。")
                            
                            col_scan, col_ai = st.columns([1, 2])
                            
                            with col_scan:
                                if st.button("🔍 1. 扫描全量评语词汇", type="primary", key="btn_neg_scan"):
                                    with st.spinner("正在提取全量词汇..."):
                                        try:
                                            from src.data.query import get_all_quality_comments
                                            import re
                                            
                                            raw_comments = get_all_quality_comments(db_url)
                                            if raw_comments:
                                                unique_terms = set()
                                                for comment in raw_comments:
                                                    if not comment: continue
                                                    terms = re.split(r'[;,，；]', str(comment))
                                                    for t in terms:
                                                        t = t.strip()
                                                        if t:
                                                            unique_terms.add(t)
                                                
                                                sorted_terms = sorted(list(unique_terms))
                                                st.session_state['neg_mining_terms'] = sorted_terms
                                                st.success(f"扫描完成！共提取 {len(sorted_terms)} 个唯一词汇。")
                                            else:
                                                st.warning("暂无评语数据。")
                                        except Exception as e:
                                            st.error(f"扫描出错: {e}")
                            if 'neg_mining_terms' in st.session_state:
                                terms = st.session_state['neg_mining_terms']
                                st.write(f"当前待分析词汇库: **{len(terms)}** 个")
                                with st.expander("查看所有待分析词汇"):
                                    st.write(", ".join(terms))
                                
                                if st.button("🧠 2. 启动 AI 负面词筛选", type="primary", key="btn_neg_ai"):
                                    with st.spinner("AI 正在分析词义并筛选负面评价..."):
                                        try:
                                            from src.utils.ai_client import call_ai_analysis
                                            import re
                                            
                                            term_list_str = ", ".join(terms)
                                            known_terms_str = ", ".join(KNOWN_NEGATIVE_TERMS)
                                            
                                            neg_system_prompt = f"""
                                            你是一位专业的白酒感官品评专家。
                                            用户将提供一份白酒品评词汇列表。
                                            
                                            任务要求：
                                            1. **识别负面评价**: 请从列表中筛选出所有明确表示负面感官体验（如异味、缺陷、口感差、外观浑浊等）的词汇。
                                            2. **排除中性/正面评价**: 排除描述正常风格（如“浓郁”、“净”）或正面评价优点的词汇。
                                            3. **分类输出**: 将筛选出的负面词汇按【外观】、【香气】、【口味】、【风格】分类列出。
                                            4. **已知负面词库**: 以下词汇在系统中被定义为负面词，如果它们出现在待分析列表中，必须将其包含在结果中:
                                            [{known_terms_str}]
                                            
                                            输出格式要求：
                                            - 使用 Markdown 列表。
                                            - 仅输出筛选后的结果，不要解释。
                                            """
                                            
                                            analysis_result = call_ai_analysis(term_list_str, neg_system_prompt)
                                            cleaned_result = re.sub(r'<think>.*?</think>', '', analysis_result, flags=re.DOTALL).strip()
                                            
                                            st.markdown("### 🚫 识别到的负面评语清单")
                                            st.markdown(cleaned_result)
                                        except Exception as e:
                                            st.error(f"AI 分析出错: {e}")

                            # Optional: Word Cloud or Bar Chart for top terms overall?
                            # User asked for "Workshop & Grade" breakdown, table is best.
                        else:
                            st.info("降级数据中未发现有效评语。")
                    else:
                        st.info("当前筛选范围内无降级数据，无需分析评语。")
                else:
                    st.warning("未找到 'comments' 字段，无法进行评语分析。")
            else:
                st.error("数据缺失: 无法找到 rank 或 rating 字段，请检查数据库结构。")
                            
                st.divider()
                st.subheader("📉 降级批次时间分布")
                
                # Filter Downgrades
                downgrade_trend_df = df[df['is_downgrade']].copy()
                
                if not downgrade_trend_df.empty:
                    # Convert to date
                    downgrade_trend_df['date'] = pd.to_datetime(downgrade_trend_df['inspect_date']).dt.date
                    
                    # Aggregate Daily Counts by Rank (Global Filter applied)
                    daily_counts = downgrade_trend_df.groupby(['date', 'rank']).size().reset_index(name='count')
                    
                    # Plot Bar Chart
                    fig_trend = px.bar(
                        daily_counts, 
                        x='date', 
                        y='count', 
                        color='rank', 
                        title="所选范围内各等级降级批次时间分布",
                        labels={'date': '日期', 'count': '降级批次数量', 'rank': '初始级别'},
                        range_x=[start_date, end_date]
                    )
                    fig_trend.update_layout(bargap=0.2)
                    st.plotly_chart(fig_trend, use_container_width=True)
                else:
                    st.info("无降级数据，无法展示时间分布。")

                
                
                st.divider()
                st.subheader("🧪 降级批次理化指标分析")
                st.info("对比 **降级批次** 与 **正常批次** 的关键理化指标差异，寻找潜在原因。")
                
                # Define Chemical Metrics
                chem_metrics = {
                    'ethyl_hexanoate': '己酸乙酯',
                    'ethyl_lactate': '乳酸乙酯',
                    'ethyl_acetate': '乙酸乙酯',
                    'n_propanol': '正丙醇',
                    'n_butanol': '正丁醇',
                    'isoamyl_alcohol': '异戊醇',
                    'ethyl_butyrate': '丁酸乙酯',
                    'methanol': '甲醇',
                    'sec_butanol': '仲丁醇',
                    'isobutanol': '异丁醇',
                    'cyclamate': '甜蜜素'
                }
                
                # Filter valid columns
                valid_chem_cols = {k: v for k, v in chem_metrics.items() if k in df.columns}
                
                if valid_chem_cols:
                    
                    # Default: All except Cyclamate
                    default_metrics = [v for k, v in valid_chem_cols.items() if k != 'cyclamate']
                    
                    sel_metrics_labels = st.multiselect(
                        "选择分析指标 (默认为除甜蜜素外的所有指标)", 
                        list(valid_chem_cols.values()), 
                        default=default_metrics,
                        key="qa_chem_metric_multi"
                    )
                    
                    if sel_metrics_labels:
                         # Prepare Data
                        import numpy as np
                        df['status'] = np.where(df['is_downgrade'], '降级', '正常')
                        
                        # Map labels to col names
                        sel_cols_map = {v: k for k, v in valid_chem_cols.items() if v in sel_metrics_labels}
                        
                        # Layout charts in 2 columns
                        chart_cols = st.columns(2)
                        
                        for i, (label, col_name) in enumerate(sel_cols_map.items()):
                            with chart_cols[i % 2]:
                                fig_box = px.box(
                                    df, 
                                    x='workshop', 
                                    y=col_name, 
                                    color='status',
                                    color_discrete_map={'降级': '#EF553B', '正常': '#636EFA'},
                                    title=f"{label} 分布对比"
                                )
                                st.plotly_chart(fig_box, use_container_width=True)
                        
                        # Consolidated Stats Table
                        with st.expander("查看详细统计数据 (平均值 ± 标准差)"):
                            # We want a table: Workshop | Status | Metric 1 | Metric 2 ...
                            # Or: Workshop | Metric | Normal Mean | Downgrade Mean ...
                            # Let's try: Groupby [Workshop, Status]. Agg Mean/Std for all sel_cols.
                            # Then pivot to wide format? it might be too wide.
                            # Alternative: Melt -> Groupby -> PivotStatus.
                            # Row: Workshop + Metric. Col: Normal (Mean±Std) | Downgrade (Mean±Std).
                            
                            stats_list = []
                            for label, col_name in sel_cols_map.items():
                                tmp = df.groupby(['workshop', 'status'])[col_name].agg(['mean', 'std', 'count']).reset_index()
                                tmp['metric'] = label
                                tmp['desc'] = tmp.apply(lambda x: f"{x['mean']:.2f}±{x['std']:.2f}", axis=1)
                                stats_list.append(tmp[['workshop', 'status', 'metric', 'desc']])
                            
                            if stats_list:
                                stats_all = pd.concat(stats_list)
                                # Pivot: Index=[Workshop, Metric], Columns=[Status], Values=[desc]
                                stats_pivot = stats_all.pivot(index=['workshop', 'metric'], columns='status', values='desc').fillna("-")
                                st.dataframe(stats_pivot, use_container_width=True)
                                
                                st.divider()
                                st.subheader("🧠 理化指标智能分析")
                                if st.button("🤖 启动理化指标智能分析", type="primary", key="ai_chem_btn"):
                                    with st.spinner("AI 正在分析理化指标差异..."):
                                        import re
                                        # Prepare Context
                                        # stats_pivot has Workshop/Metric index + Normal/Downgrade cols
                                        # Let's verify stats_pivot structure. It is multi-index on rows.
                                        # Iterate rows
                                        param_lines = []
                                        
                                        # Group by Workshop
                                        for ws in stats_pivot.index.get_level_values('workshop').unique():
                                            param_lines.append(f"【车间: {ws}】")
                                            ws_data = stats_pivot.xs(ws, level='workshop') 
                                            # ws_data index is metric
                                            for metric_name, row in ws_data.iterrows():
                                                normal_val = row.get('正常', 'N/A')
                                                downgrade_val = row.get('降级', 'N/A')
                                                param_lines.append(f"  - {metric_name}: 正常[{normal_val}] vs 降级[{downgrade_val}]")
                                            param_lines.append("")
                                            
                                        context_text = "\n".join(param_lines)
                                        
                                        metrics_system_prompt = """
                                        你是一位酿酒行业的质量数据分析专家。
                                        用户将提供各车间正常批次与降级批次的理化指标对比数据（均值±标准差）。
                                        
                                        任务要求：
                                        1. **差异分析**: 找出降级批次与正常批次差异最显著的指标（如数值明显偏低或偏高）。
                                        2. **车间横向对比**: 分析不同车间的指标表现是否存在共性问题。
                                        3. **注意**: 仅关注数据差异事实，**不需要**分析工艺原因或改进建议。
                                        
                                        输出格式要求：
                                        - 分车间分析。
                                        - 语言客观数据化。
                                        - 使用 Markdown 格式。
                                        """
                                        
                                        try:
                                            from src.utils.ai_client import call_ai_analysis
                                            analysis_result = call_ai_analysis(context_text, metrics_system_prompt)
                                            cleaned_result = re.sub(r'<think>.*?</think>', '', analysis_result, flags=re.DOTALL).strip()
                                            st.markdown(cleaned_result)
                                        except Exception as e:
                                            st.error(f"分析出错: {e}")
                    else:
                        st.info("请至少选择一个指标进行分析。")
                else:
                    st.warning("未找到相关的理化指标数据。")
                
                st.divider()
                st.subheader("🛑 负面评语挖掘 (全量词典)")
                st.info("AI 将扫描数据库中所有历史评语，自动识别并列出表示负面感官体验的词汇。")
                
                col_scan, col_ai = st.columns([1, 2])
                
                with col_scan:
                    if st.button("🔍 1. 扫描全量评语词汇", type="primary", key="btn_neg_scan"):
                        with st.spinner("正在提取全量词汇..."):
                            try:
                                from src.data.query import get_all_quality_comments
                                import re
                                
                                raw_comments = get_all_quality_comments(db_url)
                                if raw_comments:
                                    unique_terms = set()
                                    for comment in raw_comments:
                                        if not comment: continue
                                        terms = re.split(r'[;,，；]', str(comment))
                                        for t in terms:
                                            t = t.strip()
                                            if t:
                                                unique_terms.add(t)
                                    
                                    sorted_terms = sorted(list(unique_terms))
                                    st.session_state['neg_mining_terms'] = sorted_terms
                                    st.success(f"扫描完成！共提取 {len(sorted_terms)} 个唯一词汇。")
                                else:
                                    st.warning("暂无评语数据。")
                            except Exception as e:
                                st.error(f"扫描出错: {e}")

                if 'neg_mining_terms' in st.session_state:
                    terms = st.session_state['neg_mining_terms']
                    st.write(f"当前待分析词汇库: **{len(terms)}** 个")
                    with st.expander("查看所有待分析词汇"):
                        st.write(", ".join(terms))
                    
                    if st.button("🧠 2. 启动 AI 负面词筛选", type="primary", key="btn_neg_ai"):
                        with st.spinner("AI 正在分析词义并筛选负面评价..."):
                            try:
                                from src.utils.ai_client import call_ai_analysis
                                import re
                                
                                term_list_str = ", ".join(terms)
                                known_terms_str = ", ".join(KNOWN_NEGATIVE_TERMS)
                                
                                neg_system_prompt = f"""
                                你是一位专业的白酒感官品评专家。
                                用户将提供一份白酒品评词汇列表。
                                
                                任务要求：
                                1. **识别负面评价**: 请从列表中筛选出所有明确表示负面感官体验（如异味、缺陷、口感差、外观浑浊等）的词汇。
                                2. **排除中性/正面评价**: 排除描述正常风格（如“浓郁”、“净”）或正面评价优点的词汇。
                                3. **分类输出**: 将筛选出的负面词汇按【外观】、【香气】、【口味】、【风格】分类列出。
                                4. **已知负面词库**: 以下词汇在系统中被定义为负面词，如果它们出现在待分析列表中，必须将其包含在结果中:
                                [{known_terms_str}]
                                
                                输出格式要求：
                                - 使用 Markdown 列表。
                                - 仅输出筛选后的结果，不要解释。
                                """
                                
                                analysis_result = call_ai_analysis(term_list_str, neg_system_prompt)
                                cleaned_result = re.sub(r'<think>.*?</think>', '', analysis_result, flags=re.DOTALL).strip()
                                
                                st.markdown("### 🚫 识别到的负面评语清单")
                                st.markdown(cleaned_result)
                            except Exception as e:
                                st.error(f"AI 分析出错: {e}")

    elif analysis_type == "质量数据管理":
        from src.data.query import get_quality_data, delete_quality_data, delete_zero_quality_data, get_unique_quality_values
        import datetime
        
        st.write("## 质量/品评数据管理 (透视表视图)")
        
        # --- Filters ---
        st.sidebar.markdown("### 筛选条件")
        
        # Add Clean Button in Sidebar
        st.sidebar.markdown("---")
        if st.sidebar.button("🧹 清理全零及空值数据", help="删除所有理化指标均为0或空的无效记录"):
            with st.spinner("正在清理..."):
                del_count = delete_zero_quality_data(db_url)
            if del_count >= 0:
                st.sidebar.success(f"已清理 {del_count} 条无效记录")
                st.rerun()
            else:
                st.sidebar.error("清理失败")
        
        try:
            workshops = ["全部"] + get_unique_quality_values(db_url, "workshop")
            ranks = ["全部"] + get_unique_quality_values(db_url, "rank")
        except:
            workshops, ranks = ["全部"], ["全部"]
            
        sel_ws = st.sidebar.selectbox("车间", workshops, key="qm_ws")
        sel_rank = st.sidebar.selectbox("等级", ranks, key="qm_rank")
        search_id = st.sidebar.text_input("搜索品评编号", key="qm_search")
        
        # --- Query ---
        # Note: get_quality_data currently doesn't support date filtering params in signature, 
        # but we can filter dataframe or update query loop later. For now, fetch limit=2000.
        with st.spinner("正在加载数据..."):
            df = get_quality_data(
                db_url,
                workshop=sel_ws,
                rank=sel_rank,
                sample_id=search_id,
                limit=3000
            )
        
        st.write(f"共找到 **{len(df)}** 条记录")
        
        # --- Display (Pivot View) ---
        col_map = {
            "workshop": "车间",
            "sample_id": "品评编号",
            "inspect_date": "检测日期",
            "rank": "等级",
            "rating": "评级",
            "comments": "总评",
            "methanol": "甲醇",
            "ethyl_acetate": "乙酸乙酯",
            "n_propanol": "正丙醇",
            "sec_butanol": "仲丁醇",
            "isobutanol": "异丁醇",
            "n_butanol": "正丁醇",
            "ethyl_butyrate": "丁酸乙酯",
            "isoamyl_alcohol": "异戊醇",
            "ethyl_lactate": "乳酸乙酯",
            "ethyl_hexanoate": "己酸乙酯",
            "cyclamate": "甜蜜素",
            "created_at": "创建时间"
        }
        df_display = df.rename(columns=col_map)
        
        # Move Date to front if exists
        cols = list(df_display.columns)
        if "检测日期" in cols:
            # Reorder: Workshop, SampleID, Date, Rank...
            base_cols = ["车间", "品评编号", "检测日期", "等级", "评级", "总评"]
            chem_cols = [c for c in cols if c not in base_cols and c != "id" and c != "创建时间"]
            final_order = [c for c in base_cols if c in cols] + chem_cols + ["创建时间"]
            # Filter cols that actually exist
            final_order = [c for c in final_order if c in cols]
            # Keep ID hidden but in df for delete
            if "id" in cols:
                # We can't put 'id' in displayed list if we use column config to hide it, OR just keep it in.
                # Let's keep it in df but not in order list if needed?
                # Actually st.dataframe handles hidden columns via config better.
                pass
            
            df_display = df_display[final_order + (['id'] if 'id' in cols and 'id' not in final_order else [])]

        # Column Config for Chemicals (Numbers)
        chem_config = st.column_config.NumberColumn(format="%.4f")
        
        col_config = {
            "检测日期": st.column_config.DateColumn("检测日期", format="YYYY-MM-DD"),
            "创建时间": st.column_config.DatetimeColumn("创建时间", format="YYYY-MM-DD HH:mm"),
            "甲醇": chem_config,
            "乙酸乙酯": chem_config,
            "正丙醇": chem_config,
            "仲丁醇": chem_config,
            "异丁醇": chem_config,
            "正丁醇": chem_config,
            "丁酸乙酯": chem_config,
            "异戊醇": chem_config,
            "乳酸乙酯": chem_config,
            "己酸乙酯": chem_config,
            "甜蜜素": st.column_config.NumberColumn(format="%.5f"), # Cyclamate might be small
        }

        event = st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="multi-row",
            column_config=col_config,
            key="quality_grid"
        )
        
        selected_rows = event.selection.rows
        
        # --- Delete Action ---
        if selected_rows:
            st.divider()
            if st.button("🗑️ 批量删除选中记录", type="primary", key="btn_qual_del"):
                ids_to_del = df.iloc[selected_rows]['id'].tolist()
                if ids_to_del:
                    with st.spinner("正在删除..."):
                        res = delete_quality_data(db_url, ids_to_del)
                    if res >= 0:
                        st.success(f"已删除 {res} 条记录")
                        st.rerun()
                    else:
                        st.error("删除失败")

    elif analysis_type == "车间报警画像":
        from src.data.query import get_workshop_stats, get_unique_values, get_alert_details, get_parameter_daily_trends, delete_alerts
        import io
        import pandas as pd
        import plotly.express as px
        import datetime
        
        st.write("## 车间报警画像")
        
        db_url = "postgresql://admin:password@localhost:5433/winery_db"
        
        # Selection
        try:
            workshops = get_unique_values(db_url, "workshop")
        except:
            workshops = []
            
        if not workshops:
            st.warning("未找到车间数据。")
        else:
            selected_workshop = st.selectbox("选择车间", workshops)
            
            # Date Range
            col1, col2 = st.columns(2)
            today = datetime.date.today()
            with col1:
                start_date = st.date_input("开始日期", today - datetime.timedelta(days=30), key="prof_start")
            with col2:
                end_date = st.date_input("结束日期", today, key="prof_end")

            st.markdown("---")
            st.markdown("---")
            st.subheader("AI 根因分析")
            
            st.info("基于最新的日志数据，使用 Gemini Pro 3 分析首要原因。")
            
            if st.button("开始 AI 分析 (Gemini)"):
                from src.data.query import get_alert_causes
                from src.services.ai_analysis import analyze_root_causes_gemini
                
                # Gemini Key
                api_key = "sk-rN1by65lNFFOYmXoX9Dg5w2v0YCk7YkhA1lFYKUVLODaF3Dj" 
                
                with st.spinner("正在获取日志并咨询 Gemini AI..."):
                    # Fetch last 50 logs for context
                    logs_df = get_alert_causes(db_url, selected_workshop, limit=50)
                    
                    analysis_result = analyze_root_causes_gemini(api_key, logs_df)
                    st.session_state['ai_analysis_result'] = analysis_result
                    
            if 'ai_analysis_result' in st.session_state:
                st.markdown("### 分析报告")
                st.markdown(st.session_state['ai_analysis_result'])
                
            st.markdown("---")
                
            if st.button("生成画像"):
                st.session_state['show_profile'] = True
                
            if st.session_state.get('show_profile', False):
                with st.spinner("正在分析车间数据..."):
                    stats = get_workshop_stats(db_url, selected_workshop, start_date, end_date)
                    
                    # Layout
                    # KPI Row
                    st.markdown("### 关键指标")
                    kpi1, kpi2, kpi3 = st.columns(3)
                    kpi1.metric("总报警数", stats["total"])
                    
                    # Most frequent type
                    top_type = stats["by_type"].iloc[0]["alert_parameter"] if not stats["by_type"].empty else "N/A"
                    kpi2.metric("首要报警类型", top_type)
                    
                    # Most frequent stage
                    top_stage = stats["by_stage"].iloc[0]["process_stage"] if not stats["by_stage"].empty else "N/A"
                    kpi3.metric("问题高发阶段", top_stage)
                    
                    st.markdown("---")
                    
                    # Row 1: Trend (Full Width)
                    st.subheader("报警数量变化")
                    if not stats["trend"].empty:
                        fig_trend = px.line(stats["trend"], x="day", y="count", title="每日报警趋势")
                        st.plotly_chart(fig_trend, use_container_width=True)
                    else:
                        st.info("暂无趋势数据。")
                        
                    st.markdown("---")

                    # Row 2: Type & Stage (Split)
                    c1, c2 = st.columns(2)
                    
                    with c1:
                         st.subheader("报警类型分布")
                         if not stats["by_type"].empty:
                             fig_type = px.pie(stats["by_type"], names="alert_parameter", values="count", title="报警类型")
                             fig_type.update_traces(textposition='inside', textinfo='percent+label')
                             st.plotly_chart(fig_type, use_container_width=True)
                         else:
                             st.info("暂无类型数据。")
                    
                    with c2:
                        st.subheader("工艺阶段分布")
                        if not stats["by_stage"].empty:
                            fig_stage = px.bar(stats["by_stage"], x="process_stage", y="count", title="各阶段问题")
                            st.plotly_chart(fig_stage, use_container_width=True)
                        else:
                            st.info("暂无阶段数据。")
                            
                    st.markdown("---")
                    
                    # Row 3: Top 3 Parameters Daily Trend (3 Separate Rows)
                    st.subheader("Top 3 报警参数日趋势")
                    top_trends = get_parameter_daily_trends(db_url, selected_workshop, start_date, end_date, limit=3)
                    
                    if top_trends:
                        for param_name, df_trend in top_trends.items():
                            if not df_trend.empty:
                                fig_line = px.line(df_trend, x="day", y="count", title=f"{param_name} - 日趋势")
                                st.plotly_chart(fig_line, use_container_width=True)
                            else:
                                st.info(f"{param_name}: 暂无趋势数据")
                    else:
                        st.info("未找到报警参数趋势数据。")
                    
                    st.markdown("---")
                    
                    # Row 3: Details List (Full Width)
                    st.subheader("报警详情列表")
                    details_df = get_alert_details(db_url, workshop=selected_workshop, start_date=start_date, end_date=end_date)
                    if not details_df.empty:
                        # Select and Rename Columns
                        # Ensure 'id' is kept for deletion but might not need to be shown or can be hidden
                        raw_show_df = details_df.copy()
                        
                        # Prepare display dataframe
                        display_cols = ['id', 'workshop', 'process_stage', 'alert_parameter', 'alert_content', 'alert_time', 'handled_by', 'handle_content']
                        # Intersection to avoid KeyErrors if columns missing
                        display_cols = [c for c in display_cols if c in raw_show_df.columns]
                        
                        show_df = raw_show_df[display_cols].rename(columns={
                            'workshop': '车间',
                            'process_stage': '工艺阶段',
                            'alert_parameter': '报警参数',
                            'alert_content': '报警内容',
                            'alert_time': '报警时间',
                            'handled_by': '处理人',
                            'handle_content': '处理内容'
                        })

                        
                        # Apply Fuzzy Search filters
                        with st.expander("表格搜索 / 筛选 (点击展开)"):
                            cols = st.columns(4)
                            # Create search inputs for each column
                            search_filters = {}
                            
                            # Row 1
                            search_filters['车间'] = cols[0].text_input("搜索 车间")
                            search_filters['工艺阶段'] = cols[1].text_input("搜索 工艺阶段")
                            search_filters['报警参数'] = cols[2].text_input("搜索 报警参数")
                            search_filters['处理人'] = cols[3].text_input("搜索 处理人")
                            
                            # Row 2
                            cols2 = st.columns(3)
                            search_filters['报警内容'] = cols2[0].text_input("搜索 报警内容")
                            search_filters['处理内容'] = cols2[1].text_input("搜索 处理内容")
                            # alert_time is handled by main date picker, but fuzzy string search could also be useful for specific hour?
                            # Let's add it as string search just in case.
                            search_filters['报警时间'] = cols2[2].text_input("搜索 报警时间 (字符串匹配)")
                            
                            # Apply filters
                            for col_name, search_val in search_filters.items():
                                if search_val:
                                    # Use case-insensitive containment
                                    show_df = show_df[show_df[col_name].astype(str).str.contains(search_val, case=False, na=False)]
                        # Define Action Container (Visually Top)
                        action_container = st.container()
                        
                        st.caption("注：请勾选左侧复选框选择行。")
                        st.markdown(f"**数据统计：总数 {len(details_df)} 条 | 筛选后 {len(show_df)} 条**")

                        # Configure columns for better display (Text wrapping workaround using width)
                        column_config = {
                            "报警内容": st.column_config.TextColumn("报警内容", width="medium"),
                            "处理内容": st.column_config.TextColumn("处理内容", width="medium"),
                            "id": st.column_config.NumberColumn("ID", disabled=True, width="small"), # Show ID for verification? Or hide_index
                        }

                        # View Mode Toggle
                        view_mode = st.radio("列表显示模式", ["管理模式 (支持选择/删除)", "阅读模式 (自动折行)"], horizontal=True, key="list_view_mode")
                        
                        selected_rows = []
                        event = None
                        
                        if "管理" in view_mode:
                            # Manage Mode: DataFrame with selection
                            st.caption("注：在此模式下勾选复选框可删除数据。文字可能被截断，请切换至阅读模式查看全文。")
                            
                            # Calculate appropriate height
                            dynamic_height = (len(show_df) + 1) * 35 + 3
                            
                            event = st.dataframe(
                                show_df,
                                use_container_width=True,
                                hide_index=True,
                                height=dynamic_height,
                                column_config=column_config,
                                on_select="rerun",
                                selection_mode="multi-row"
                            )
                            selected_rows = event.selection.get("rows")
                        else:
                            # Read Mode: Table with wrapping
                            st.caption("注：此模式下支持文字自动折行，但不支持行选择。")
                            st.table(show_df)
                        
                        selected_rows = event.selection.get("rows") if event else []
                        
                        # Render Actions inside the top container
                        with action_container:
                            col_act1, col_act2 = st.columns([1, 1])
                            
                            with col_act1:
                                if "管理" in view_mode:
                                    if selected_rows:
                                        st.error(f"已选择 {len(selected_rows)} 条记录")
                                        if st.button("删除选中记录", type="primary"):
                                            # Map selected row indices to IDs
                                            # Check if ID column exists
                                            if 'id' in show_df.columns:
                                                ids_to_delete = show_df.iloc[selected_rows]['id'].tolist()
                                                try:
                                                    delete_alerts(db_url, ids_to_delete)
                                                    st.success(f"成功删除 {len(ids_to_delete)} 条记录。")
                                                    st.rerun()
                                                except Exception as e:
                                                    st.error(f"删除失败: {e}")
                                            else:
                                                st.error("无法删除：数据源缺少 ID 字段。")
                                    else:
                                        st.button("删除选中记录", disabled=True)
                                else:
                                    st.button("删除选中记录", disabled=True)

                            with col_act2:
                                # Excel Export
                                # Use an in-memory buffer
                                buffer = io.BytesIO()
                                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                                    show_df.to_excel(writer, index=False, sheet_name='Alerts')
                                
                                st.download_button(
                                    label="导出 Excel",
                                    data=buffer.getvalue(),
                                    file_name=f"alert_export_{datetime.date.today()}.xlsx",
                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                                )
                    else:
                        st.info("暂无报警详情数据。")

    elif analysis_type == "多车间对比分析":
        from src.data.query import get_multi_workshop_stats, get_weekly_stats, get_unique_values
        from src.services.ai_analysis import generate_comparison_report_v2, generate_comparison_report_gemini
        import plotly.express as px
        import datetime
        
        st.write("## 多车间报警对比 (AI 增强版)")
        db_url = "postgresql://admin:password@localhost:5433/winery_db"
        
        try:
            all_workshops = get_unique_values(db_url, "workshop")
        except:
            all_workshops = []
        
        # Sidebar Controls
        st.sidebar.markdown("### 对比设置")
        selected_workshops = st.sidebar.multiselect("选择车间", all_workshops, default=all_workshops[:3] if len(all_workshops)>3 else all_workshops)
        
        today = datetime.date.today()
        start_date = st.sidebar.date_input("开始日期", today - datetime.timedelta(days=30), key="multi_start")
        end_date = st.sidebar.date_input("结束日期", today, key="multi_end")
        
        st.sidebar.markdown("### 模型设置")
        model_choice = st.sidebar.radio("选择 AI 模型", ["DeepSeek V2 (Default)", "Gemini Pro 3 (Preview)"])
            
        if st.sidebar.button("生成对比报告"):
            if not selected_workshops:
                st.warning("请至少选择一个车间。")
            else:
                with st.spinner(f"正在聚合数据并调用 {model_choice} 生成报告..."):
                    # 1. Get Stats (General)
                    stats = get_multi_workshop_stats(db_url, selected_workshops, start_date, end_date)
                    
                    # 2. Get Stats (Weekly)
                    weekly_stats = get_weekly_stats(db_url, selected_workshops, start_date, end_date)
                    
                    if stats['summary'].empty:
                         st.info("所选时段未找到数据。")
                    else:
                        # 2. Visuals - Weekly Bar Chart
                        st.subheader("周度报警对比 (柱状图)")
                        if "long_df" in weekly_stats and not weekly_stats["long_df"].empty:
                             # Sort by week range to ensure correct order
                             chart_df = weekly_stats["long_df"].sort_values("week_start")
                             fig_bar = px.bar(
                                 chart_df, 
                                 x="week_range", 
                                 y="count", 
                                 color="workshop", 
                                 barmode='group',
                                 title="各车间周度报警数量",
                                 text="count" 
                             )
                             fig_bar.update_traces(textposition='outside')
                             st.plotly_chart(fig_bar, use_container_width=True)
                             
                             # Chart 2: Clustered by Workshop
                             st.subheader("车间趋势分析 (按车间聚类)")
                             fig_bar_2 = px.bar(
                                 chart_df, 
                                 x="workshop", 
                                 y="count", 
                                 color="week_range", 
                                 barmode='group',
                                 title="各车间周度趋势",
                                 text="count"
                             )
                             fig_bar_2.update_traces(textposition='outside')
                             st.plotly_chart(fig_bar_2, use_container_width=True)

                        elif not stats["trends"].empty:
                             # Fallback to daily line
                             fig_trend = px.line(stats["trends"], x="day", y="count", color="workshop", title="各车间每日报警数量")
                             st.plotly_chart(fig_trend, use_container_width=True)
                        
                        # 3. AI Report
                        st.markdown("---")
                        st.subheader("AI 综合报告")
                        
                        if model_choice == "DeepSeek V2 (Default)":
                            api_key = "sk-af713c71bd5e4b86b1e7c2e36be1044a"
                            report = generate_comparison_report_v2(api_key, stats, weekly_stats)
                        else:
                            # Gemini
                            gemini_key = "sk-rN1by65lNFFOYmXoX9Dg5w2v0YCk7YkhA1lFYKUVLODaF3Dj"
                            report = generate_comparison_report_gemini(gemini_key, stats, weekly_stats)
                            
                        st.session_state['comparison_report'] = report
        
        # Persist result
        if 'comparison_report' in st.session_state:
             if 'comparison_report' not in locals(): 
                  st.subheader("AI 综合报告 (已缓存)")
             st.markdown(st.session_state['comparison_report'])

    elif analysis_type == "多车间报警统计分析":
        from src.data.query import get_multi_workshop_stats, get_unique_values
        import plotly.express as px
        import datetime
        import pandas as pd
        
        st.write("## 多车间报警统计分析")
        
        try:
            all_workshops = get_unique_values(db_url, "workshop")
        except:
            all_workshops = []
        
        # Sidebar Controls
        st.sidebar.markdown("### 对比设置")
        selected_workshops = st.sidebar.multiselect("选择车间", all_workshops, default=all_workshops[:3] if len(all_workshops)>3 else all_workshops)
        
        today = datetime.date.today()
        start_date = st.sidebar.date_input("开始日期", today - datetime.timedelta(days=30), key="stat_multi_start")
        end_date = st.sidebar.date_input("结束日期", today, key="stat_multi_stop")
        
        if not selected_workshops:
            st.warning("请至少选择一个车间。")
        else:
            # Persist state
            if st.button("生成统计分析", type="primary"):
                st.session_state['show_multi_stats'] = True
                with st.spinner("正在聚合数据..."):
                    st.session_state['multi_stats_data'] = get_multi_workshop_stats(db_url, selected_workshops, start_date, end_date)
            
            if st.session_state.get('show_multi_stats'):
                stats = st.session_state.get('multi_stats_data', {})
                
                # 1. Summary Metrics
                st.subheader("1. 总体概况")
                summary_df = stats.get("summary", pd.DataFrame())
                if not summary_df.empty:
                    # Metrics Row
                    cols = st.columns(len(summary_df))
                    for idx, row in summary_df.iterrows():
                        with cols[idx % 3]: # Wrap every 3
                            st.metric(label=f"{row['workshop']} 报警总数", value=row['total_count'])
                    
                    # Comparison Bar
                    fig_summary = px.bar(summary_df, x="workshop", y="total_count", color="workshop", title="各车间报警总量对比")
                    st.plotly_chart(fig_summary, use_container_width=True)
                else:
                    st.info("暂无数据。")
                
                st.markdown("---")
                
                # 2. Trend Analysis
                st.subheader("2. 趋势分析 (日趋势)")
                trends_df = stats.get("trends", pd.DataFrame())
                
                if not trends_df.empty:
                    # trends_df has 'day', 'workshop', 'count'
                    fig_trend = px.line(trends_df, x="day", y="count", color="workshop", title="各车间日报警趋势")
                    st.plotly_chart(fig_trend, use_container_width=True)
                else:
                    st.info("暂无趋势数据。")

                st.markdown("---")

                # 3. Top Causes Breakdown
                st.subheader("3. 核心报警参数对比")
                top_causes = stats.get("top_causes", {})
                
                if not top_causes.empty:
                    # top_causes is already a DataFrame with [workshop, alert_parameter, count]
                    # Filter top 5 per workshop
                    df_list = []
                    for w in selected_workshops:
                        w_df = top_causes[top_causes['workshop'] == w].head(5)
                        if not w_df.empty:
                            df_list.append(w_df)
                    
                    if df_list:
                        all_causes_df = pd.concat(df_list)
                        fig_causes = px.bar(
                            all_causes_df, 
                            x="alert_parameter", 
                            y="count", 
                            color="workshop", 
                            title="各车间 Top 5 报警参数", 
                            barmode='group',
                            labels={'alert_parameter': '报警参数', 'count': '报警数量'}
                        )
                        st.plotly_chart(fig_causes, use_container_width=True, height=600)
                    else:
                        st.info("暂无参数详情数据。")
                else:
                    st.info("暂无参数详情数据。")
                
                st.markdown("---")
                

                
                # 5. Pivot Table
                st.subheader("5. 报警参数交叉透视表")
                
                if not top_causes.empty:
                    # Filter for selected workshops
                    pivot_source = top_causes[top_causes['workshop'].isin(selected_workshops)].copy()
                    
                    if not pivot_source.empty:
                        # Create Pivot Table
                        # Index: alert_parameter, Columns: workshop, Values: count, Agg: sum
                        pivot_df = pd.pivot_table(
                            pivot_source, 
                            values='count', 
                            index='alert_parameter', 
                            columns='workshop', 
                            aggfunc='sum', 
                            fill_value=0, 
                            margins=True, 
                            margins_name='总计'
                        )
                        
                        # Sort by Total (descending), dropping the 'Total' row first to sort, then appending
                        # Actually standard pivot with margins puts Total at bottom.
                        # We want to sort the rows by the 'Total' column descending (excluding the Total row itself)
                        
                        # params_only = pivot_df.drop('总计')
                        # params_sorted = params_only.sort_values('总计', ascending=False)
                        # final_pivot = pd.concat([params_sorted, pivot_df.loc[['总计']]])
                        
                        # Simpler approach: Sort everything, then move '总计' to bottom
                        pivot_df = pivot_df.sort_values(by='总计', ascending=False)
                        
                        # Move '总计' row to bottom if it's mixed in (though it should be largest usually, but let's be safe)
                        # Actually if we sort descending, '总计' (Grand Total) will definitely be at top (sum of all).
                        # We want '总计' at bottom? 
                        # User example has "车间总计" at the bottom.
                        
                        # So:
                        # 1. Drop '总计' row
                        # 2. Sort remaining rows by '总计' column DESC
                        # 3. Append '总计' row back
                        
                        total_row = pivot_df.loc[['总计']]
                        data_rows = pivot_df.drop('总计').sort_values(by='总计', ascending=False)
                        final_pivot = pd.concat([data_rows, total_row])
                        
                        # Rename Index
                        final_pivot.index.name = "预警参数"
                        # Rename "总计" index to "车间总计" matches user example
                        final_pivot = final_pivot.rename(index={'总计': '车间总计'})
                        
                        # Display with selection
                        pivot_event = st.dataframe(
                            final_pivot, 
                            use_container_width=True,
                            selection_mode=["single-row", "single-column"],
                            on_select="rerun"
                        )
                        
                        selection = pivot_event.selection
                        if selection and (selection.get("rows") or selection.get("columns")):
                            sel_rows = selection.get("rows")
                            sel_cols = selection.get("columns")
                            
                            # Determine filters
                            # Row logic
                            selected_param = None
                            if sel_rows:
                                row_idx = sel_rows[0]
                                raw_param = final_pivot.index[row_idx]
                                if raw_param != "车间总计":
                                    selected_param = raw_param
                                else:
                                    # Clicked Total Row -> All params
                                    selected_param = "All"
                            else:
                                # Column only click -> All params
                                selected_param = "All"
                                
                            # Column logic
                            selected_workshop = None
                            if sel_cols:
                                raw_ws = sel_cols[0]
                                if raw_ws != "总计":
                                    selected_workshop = raw_ws
                                else:
                                    # Clicked Total Column -> All workshops
                                    selected_workshop = "All"
                            else:
                                # Row only click -> All workshops (implied by row total?)
                                # Or should we default to all workshops if row is clicked?
                                # Usually pivot row click means "This param, all workshops"
                                selected_workshop = "All"
                                
                            st.markdown(f"### 🔍 交叉透视明细: {selected_workshop if selected_workshop != 'All' else '所有车间'} - {selected_param if selected_param != 'All' else '所有参数'}")

                            # Query using existing function
                            from src.data.query import get_alert_details
                            
                            p_ws_arg = selected_workshop if selected_workshop != "All" else None
                            # Use list for workshops if None/All? 
                            # get_alert_details expects single workshop string or None (if None matches all? No, query.py usually filters if val provided)
                            # Let's check get_alert_details: if workshop and workshop != "All": filter.
                            # So passing "All" or None works for "All".
                            # BUT we must respect the GLOBAL filters (selected_workshops) too?
                            # If selected_workshop is "All", we should probably restrict to `selected_workshops`?
                            # get_alert_details handles single "workshop" arg.
                            # If we pass None, it queries ALL in DB.
                            # We might need to filter by `selected_workshops` if the user selected a subset in sidebar.
                            # But get_alert_details doesn't take list of workshops.
                            # We can filter the result DF.
                            
                            # However, for specific workshop column click, we pass that workshop.
                            
                            p_param_arg = selected_param if selected_param != "All" else None
                            
                            details_pivot = get_alert_details(
                                db_url, 
                                workshop=p_ws_arg, 
                                alert_parameter=p_param_arg, 
                                start_date=start_date, 
                                end_date=end_date
                            )
                            
                            # If "All" workshops selected, we must enforce `selected_workshops` scope
                            # because `get_alert_details` with workshop=None returns entire DB for that date range.
                            if p_ws_arg is None or p_ws_arg == "All":
                                if details_pivot is not None and not details_pivot.empty:
                                    details_pivot = details_pivot[details_pivot['workshop'].isin(selected_workshops)]
                            
                            if not details_pivot.empty:
                                # 3-Day Trend Chart
                                # Ensure datetime index
                                trend_source = details_pivot.copy()
                                trend_source['alert_time'] = pd.to_datetime(trend_source['alert_time'])
                                trend_source = trend_source.set_index('alert_time')
                                
                                # Resample by 3 Days
                                trend_3d = trend_source.resample('3D').size().reset_index(name='count')
                                
                                if not trend_3d.empty:
                                    st.markdown("##### 📈 报警数量趋势 (每3天)")
                                    fig_trend_3d = px.bar(
                                        trend_3d, 
                                        x='alert_time', 
                                        y='count', 
                                        title=f"{selected_workshop if selected_workshop != 'All' else '所有车间'} - {selected_param if selected_param != 'All' else '所有参数'} 报警趋势 (每3天)",
                                        labels={'alert_time': '时间 (3天周期)', 'count': '报警数量'}
                                    )
                                    st.plotly_chart(fig_trend_3d, use_container_width=True)
                                
                                # Extract content details
                                import re
                                def extract_info(content):
                                    span = ""
                                    actual = ""
                                    standard = ""
                                    
                                    # Regex patterns
                                    p_span = re.search(r"第(\d+)甑", content)
                                    if p_span:
                                        span = p_span.group(1)
                                        
                                    p_actual = re.search(r"当前值[:：]?\s*([0-9\.]+[a-zA-Z%]*)", content)
                                    if p_actual:
                                        actual = p_actual.group(1)
                                        
                                    p_standard = re.search(r"范围[:：]\s*([^）\)]+)", content)
                                    if p_standard:
                                        standard = p_standard.group(1)
                                        
                                    return pd.Series([span, actual, standard])

                                if 'alert_content' in details_pivot.columns:
                                    details_pivot[['跨', '实际值', '标准值']] = details_pivot['alert_content'].apply(extract_info)

                                display_cols = ["alert_time", "workshop", "alert_parameter", "alert_content", "实际值", "标准值", "handled_by", "handle_content"]
                                col_map = {
                                    "alert_time": "报警时间",
                                    "workshop": "车间",
                                    "alert_parameter": "报警参数",
                                    "alert_content": "报警内容",
                                    "handled_by": "处理人",
                                    "handle_content": "处理内容"
                                }
                                st.table(details_pivot[display_cols].rename(columns=col_map))
                                
                                # AI Analysis Button
                                st.markdown("#### 🧠 智能分析")
                                if st.button("🤖 AI 智能分析处理原因", key="btn_analyze_handling"):
                                    # Get API Key from earlier input or session state
                                    # Fallback to a default if not set (conceptually) or ask user
                                    # For this feature, we assume the user might have set it in the "Comparison" page or we use a hardcoded one for demo/proxy
                                    # As per previous logic, let's see if we can access session state or define it.
                                    # Ideally should reuse the key from the sidebar or session.
                                    
                                    # Default API Key provided by user
                                    default_key = "sk-rN1by65lNFFOYmXoX9Dg5w2v0YCk7YkhA1lFYKUVLODaF3Dj"
                                    
                                    api_key = st.session_state.get('api_key', default_key)
                                    if not api_key:
                                        st.warning("请配置 API Key。")
                                        api_key = st.text_input("请输入 Gemini API Key", value=default_key, key="temp_api_key_handling", type="password")
                                    
                                    if api_key:
                                        with st.spinner("🤖 AI 正在分析处理记录 (包含近7天趋势对比)，请稍候..."):
                                            # Fetch history data (Last 7 Days)
                                            from datetime import timedelta
                                            
                                            # Determine current context date range end or use today
                                            curr_end_dt = pd.to_datetime(end_date)
                                            hist_end_dt = curr_end_dt
                                            hist_start_dt = hist_end_dt - timedelta(days=7)
                                            
                                            # Re-use extract logic for history if needed?
                                            # Usually just raw content is enough for context.
                                            
                                            from src.data.query import get_alert_details
                                            history_df = get_alert_details(
                                                db_url,
                                                workshop=p_ws_arg,
                                                alert_parameter=p_param_arg, # Same context
                                                start_date=hist_start_dt.date(),
                                                end_date=hist_end_dt.date()
                                            )
                                            
                                            # Filter history by workshop if "All" was selected originally and we filtered locally
                                            if p_ws_arg is None or p_ws_arg == "All":
                                                if history_df is not None and not history_df.empty:
                                                    history_df = history_df[history_df['workshop'].isin(selected_workshops)]
                                            
                                            from src.services.ai_analysis import analyze_handling_content
                                            analysis_result = analyze_handling_content(api_key, details_pivot, history_df)
                                            
                                            st.markdown("### 📊 处理原因归类及趋势分析报告")
                                            st.markdown(analysis_result)
                            else:
                                st.info("未查询到透视明细记录。")
                    else:
                         st.info("当前筛选无数据。")
                else:
                    st.info("暂无数据。")

    elif analysis_type == "检验标准管理":
        from src.data.specs import get_all_specs, update_specs_from_df
        
        st.write("## ⚙️ 检验标准管理")
        st.info("在此页面您可以直接修改各项指标的规格上限 (USL) 和下限 (LSL)。修改后请点击“保存更改”按钮。")
        
        # Load Data
        df = get_all_specs(db_url)
        
        if not df.empty:
            # Drop Updated At for display clarity or keep it read-only
            # Allow editing lsl and usl
            
            # Configure Column Config
            column_config = {
                "lsl": st.column_config.NumberColumn("规格下限 (LSL)", format="%.2f", step=0.01),
                "usl": st.column_config.NumberColumn("规格上限 (USL)", format="%.2f", step=0.01),
                "metric_label": st.column_config.TextColumn("指标名称", disabled=True),
                "stage": st.column_config.TextColumn("阶段 (entry/exit)", disabled=True),
                "metric_col": st.column_config.TextColumn("内部字段", disabled=True),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "updated_at": st.column_config.DatetimeColumn("最后更新时间", disabled=True, format="YYYY-MM-DD HH:mm")
            }
            
            edited_df = st.data_editor(
                df,
                column_config=column_config,
                use_container_width=True,
                hide_index=True,
                num_rows="fixed",
                key="specs_editor"
            )
            
            if st.button("💾 保存更改", type="primary"):
                try:
                    update_specs_from_df(db_url, edited_df)
                    st.success("✅ 设置已保存！新标准将立即生效。")
                    st.rerun()
                except Exception as e:
                    st.error(f"保存失败: {e}")
        else:
            st.error("未能加载规格数据，请检查数据库连接。")
            
    elif analysis_type == "馏酒数据分析":
        st.write("## 🍶 馏酒数据分析")
        from src.data.distillation_query import get_distillation_data, get_unique_distillation_values
        import datetime
        import plotly.express as px
        import pandas as pd
        
        st.write("## 🍶 馏酒数据分析")
        
        # --- Definition Info ---
        with st.expander("ℹ️ 糟醅类型定义 (系统常识)", expanded=False):
            st.markdown("""
            **馏酒数据糟醅类型判定规则:**
            - **楂醅**: 1级酒时长 > 1 且 2级酒时长 > 1
            - **面糟**: 1级酒时长 < 1 且 2级酒时长 < 1
            - **水醅**: 其他情况
            
            **数据过滤规则 (剔除无效数据):**
            - 装甑效率 < 80
            - 1级酒时长 > 25
            - 2级酒时长 > 25
            - 3级酒时长 > 50
            - 酒尾时长 > 125
            - 装甑时长 > 100
            """)


        # --- Filters ---
        st.sidebar.markdown("### 筛选条件")
        try:
            workshops = get_unique_distillation_values(db_url, "workshop")
            teams = ["全部"] + get_unique_distillation_values(db_url, "team")
        except Exception as e:
            st.error(f"Error loading filters: {e}")
            workshops, teams = [], ["全部"]
            
        # Default workshops: 11, 12, 13
        default_ws_names = ["十一车间", "十二车间", "十三车间"]
        default_selection = []
        if workshops:
             for ws in workshops:
                 for target in default_ws_names:
                     if target in ws:
                         default_selection.append(ws)
        
        sel_ws = st.sidebar.multiselect("车间", workshops, default=default_selection, key="dd_ws")
        sel_team = st.sidebar.selectbox("班组", teams, key="dd_team")
        
        today = datetime.date.today()
        # Default start date: 20250901
        default_start = datetime.date(2025, 9, 1)
        start_date = st.sidebar.date_input("开始日期", default_start, key="dd_start")
        end_date = st.sidebar.date_input("结束日期", today, key="dd_end")
        
        if st.sidebar.button("查询", key="dd_query") or st.session_state.get('dd_run_query', True):
            st.session_state['dd_run_query'] = True
            
            with st.spinner("正在加载数据..."):
                df = get_distillation_data(
                    db_url,
                    workshop=sel_ws,
                    team=sel_team,
                    start_date=start_date,
                    end_date=end_date,
                    limit=None
                )
                
                # Apply Data Filtering "Common Sense"
                # Track initial counts per workshop for Zhapei type before filtering
                if not df.empty and 'zaopei_type' in df.columns:
                    df_zhapei_before = df[df['zaopei_type'] == '楂钅']
                    initial_zhapei_counts = df_zhapei_before.groupby('workshop').size().to_dict()
                
                # Filter out: efficiency < 90, L1 > 25, L2 > 25, L3 > 50, Tail > 125, Load > 100
                if not df.empty:
                    initial_count = len(df)
                    df = df[
                        (df['efficiency'] >= 80) &
                        (df['level1_duration'] <= 25) &
                        (df['level2_duration'] <= 25) &
                        (df['level3_duration'] <= 50) &
                        (df['tail_duration'] <= 125) &
                        (df['load_duration'] <= 100)
                    ]
                    filtered_count = len(df)
                    if initial_count > filtered_count:
                        st.info(f"根据系统常识过滤掉 {initial_count - filtered_count} 条异常数据")
            
            if not df.empty and 'zaopei_type' in df.columns:
                # Filter for "楂醅" (Zhapei)
                df_zhapei = df[df['zaopei_type'] == '楂醅']
                
                if not df_zhapei.empty:
                    st.success(f"找到 {len(df_zhapei)} 条楂醅记录")
                    
                    st.divider()
                    st.markdown("### 📊 楂醅数据车间对比")
                    
                    # Columns to analyze
                    metrics = {
                        "efficiency": "装甑效率",
                        "level1_duration": "1级酒时长",
                        "level2_duration": "2级酒时长",
                        "level3_duration": "3级酒时长",
                        "tail_duration": "酒尾时长",
                        "load_duration": "装甑时长",
                        "load_layers": "装甑层数",
                        "load_height": "装甑高度"
                    }
                    
                    # Groupby Workshop - calculate mean and count
                    agg_df = df_zhapei.groupby('workshop')[list(metrics.keys())].mean().reset_index()
                    count_df = df_zhapei.groupby('workshop').size().reset_index(name='record_count')
                    
                    # Merge count with aggregated data
                    agg_df = agg_df.merge(count_df, on='workshop')
                    
                    # Calculate filtered out counts per workshop
                    if 'initial_zhapei_counts' in locals():
                        agg_df['filtered_count'] = agg_df['workshop'].apply(
                            lambda ws: initial_zhapei_counts.get(ws, 0) - count_df[count_df['workshop'] == ws]['record_count'].iloc[0] if ws in initial_zhapei_counts else 0
                        )
                    else:
                        agg_df['filtered_count'] = 0
                    
                    # Round decimals
                    agg_df = agg_df.round(2)
                    
                    # Rename columns for display
                    display_agg = agg_df.rename(columns=metrics)
                    display_agg = display_agg.rename(columns={'record_count': '参与计算的数量', 'filtered_count': '被踢除的条数'})
                    
                    # Hide count columns from display
                    display_agg = display_agg.drop(columns=['参与计算的数量', '被踢除的条数'])
                    
                    st.dataframe(display_agg, use_container_width=True)
                    
                    # Visualization (Grid Layout - 3 per row)
                    metrics_items = list(metrics.items())
                    for i in range(0, len(metrics_items), 3):
                        cols = st.columns(3)
                        for j in range(3):
                            if i + j < len(metrics_items):
                                col_key, title = metrics_items[i+j]
                                with cols[j]:
                                    fig = px.bar(
                                        agg_df, 
                                        x='workshop', 
                                        y=col_key, 
                                        title=f"{title} (楂醅)",
                                        text=col_key,
                                        color='workshop'
                                    )
                                    fig.update_traces(textposition='outside')
                                    st.plotly_chart(fig, use_container_width=True)
                                    
                    st.divider()
                    with st.expander("📦 箱线图分析 (分布详情)", expanded=False):
                        # Box Plot Visualization (Grid Layout - 3 per row)
                        for i in range(0, len(metrics_items), 3):
                            cols = st.columns(3)
                            for j in range(3):
                                if i + j < len(metrics_items):
                                    col_key, title = metrics_items[i+j]
                                    with cols[j]:
                                        fig = px.box(
                                            df_zhapei, 
                                            x='workshop', 
                                            y=col_key, 
                                            title=f"{title} 分布 (楂醅)",
                                            color='workshop'
                                        )
                                        st.plotly_chart(fig, use_container_width=True)
                                        
                    st.divider()
                    st.markdown("### 📈 7天周期趋势分析 (车间对比)")
                    
                    # Ensure production_date is datetime
                    if 'production_date' in df_zhapei.columns:
                        df_trend = df_zhapei.copy()
                        df_trend['production_date'] = pd.to_datetime(df_trend['production_date'])
                        
                        # Resample by 7 Days and Workshop
                        # We need to set index to date for resampling
                        # Group by workshop first, then resample
                        
                        trend_data = []
                        for ws in df_trend['workshop'].unique():
                            ws_df = df_trend[df_trend['workshop'] == ws].set_index('production_date')
                            # Resample 7D and calc mean
                            ws_resampled = ws_df[list(metrics.keys())].resample('7D').mean().reset_index()
                            ws_resampled['workshop'] = ws
                            trend_data.append(ws_resampled)
                        
                        if trend_data:
                            final_trend_df = pd.concat(trend_data)
                            
                            # Sort by date
                            final_trend_df = final_trend_df.sort_values('production_date')
                            
                            # Sort by date
                            final_trend_df = final_trend_df.sort_values('production_date')
                            
                            # Display Trend Data Table
                            with st.expander("📅 查看 7天周期趋势数据表", expanded=False):
                                # Rename cols for display
                                display_trend = final_trend_df.rename(columns=metrics).round(2)
                                st.dataframe(display_trend, use_container_width=True)
                            
                            # Visualization (Grid Layout)
                            for i in range(0, len(metrics_items), 3):
                                cols = st.columns(3)
                                for j in range(3):
                                    if i + j < len(metrics_items):
                                        col_key, title = metrics_items[i+j]
                                        with cols[j]:
                                            fig = px.line(
                                                final_trend_df, 
                                                x='production_date', 
                                                y=col_key, 
                                                color='workshop',
                                                title=f"{title} 趋势 (7天周期)",
                                                markers=True
                                            )
                                            st.plotly_chart(fig, use_container_width=True)
                            
                else:
                    st.warning("所选范围内没有找到‘楂醅’类型的数据。")
                    
                # Filter for "水醅" (Shuipei)
                df_shuipei = df[df['zaopei_type'] == '水醅'].copy()
                
                if not df_shuipei.empty:
                    st.divider()
                    st.divider()
                    with st.expander("📊 水醅数据车间对比", expanded=False):
                        st.success(f"找到 {len(df_shuipei)} 条水醅记录")
                        
                        # Columns to analyze (Same as Zhapei)
                        metrics = {
                            "efficiency": "装甑效率",
                            "level1_duration": "1级酒时长",
                            "level2_duration": "2级酒时长",
                            "level3_duration": "3级酒时长",
                            "tail_duration": "酒尾时长",
                            "load_duration": "装甑时长",
                            "load_layers": "装甑层数",
                            "load_height": "装甑高度"
                        }
                        metrics_items = list(metrics.items())

                        # Logic: Mask L1 < 1 and L2 < 1 for averages
                        # We work on a copy for aggregation to avoid affecting original df used for box/trend if needed
                        
                        df_shuipei_agg = df_shuipei.copy()
                        df_shuipei_agg.loc[df_shuipei_agg['level1_duration'] < 1, 'level1_duration'] = None
                        df_shuipei_agg.loc[df_shuipei_agg['level2_duration'] < 1, 'level2_duration'] = None
                        
                        # Groupby Workshop
                        agg_df_shuipei = df_shuipei_agg.groupby('workshop')[list(metrics.keys())].mean().reset_index()
                        agg_df_shuipei = agg_df_shuipei.round(2)
                        
                        display_agg_shuipei = agg_df_shuipei.rename(columns=metrics)
                        st.dataframe(display_agg_shuipei, use_container_width=True)
                        
                        # Visualization (Bar Charts)
                        for i in range(0, len(metrics_items), 3):
                            cols = st.columns(3)
                            for j in range(3):
                                if i + j < len(metrics_items):
                                    col_key, title = metrics_items[i+j]
                                    with cols[j]:
                                        fig = px.bar(
                                            agg_df_shuipei, 
                                            x='workshop', 
                                            y=col_key, 
                                            title=f"{title} (水醅 - 均值)",
                                            text=col_key,
                                            color='workshop'
                                        )
                                        fig.update_traces(textposition='outside')
                                        st.plotly_chart(fig, use_container_width=True)
                                    
                    st.divider()
                    with st.expander("📦 水醅箱线图分析 (分布详情)", expanded=False):
                        for i in range(0, len(metrics_items), 3):
                            cols = st.columns(3)
                            for j in range(3):
                                if i + j < len(metrics_items):
                                    col_key, title = metrics_items[i+j]
                                    with cols[j]:
                                        fig = px.box(
                                            df_shuipei, 
                                            x='workshop', 
                                            y=col_key, 
                                            title=f"{title} 分布 (水醅)",
                                            color='workshop'
                                        )
                                        st.plotly_chart(fig, use_container_width=True)
                                        
                    st.divider()
                    st.divider()
                    with st.expander("📈 水醅 7天周期趋势分析 (车间对比)", expanded=False):
                        if 'production_date' in df_shuipei_agg.columns:
                            df_trend_s = df_shuipei_agg.copy()
                            # Use the masked dataframe for trend averages too
                            
                            df_trend_s['production_date'] = pd.to_datetime(df_trend_s['production_date'])
                            
                            trend_data_s = []
                            for ws in df_trend_s['workshop'].unique():
                                ws_df = df_trend_s[df_trend_s['workshop'] == ws].set_index('production_date')
                                ws_resampled = ws_df[list(metrics.keys())].resample('7D').mean().reset_index()
                                ws_resampled['workshop'] = ws
                                trend_data_s.append(ws_resampled)
                            
                            if trend_data_s:
                                final_trend_s = pd.concat(trend_data_s)
                                final_trend_s = final_trend_s.sort_values('production_date')
                                
                                # Add Data Table for consistency
                                with st.expander("📅 查看 7天周期趋势数据表 (水醅)", expanded=False):
                                    display_trend_s = final_trend_s.rename(columns=metrics).round(2)
                                    st.dataframe(display_trend_s, use_container_width=True)
                                
                                for i in range(0, len(metrics_items), 3):
                                    cols = st.columns(3)
                                    for j in range(3):
                                        if i + j < len(metrics_items):
                                            col_key, title = metrics_items[i+j]
                                            with cols[j]:
                                                fig = px.line(
                                                    final_trend_s, 
                                                    x='production_date', 
                                                    y=col_key, 
                                                    color='workshop',
                                                    title=f"{title} 趋势 (7天周期 - 水醅)",
                                                    markers=True
                                                )
                                                st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning("所选范围内没有找到‘水醅’类型的数据。")
            elif df.empty:
                st.info("无符合条件的数据。")

            elif df.empty:
                st.info("无符合条件的数据。")

    elif analysis_type == "甑锅生产数据分析":
        from src.data.pot_production_query import get_pot_production_data, get_unique_pot_production_values
        import datetime
        import pandas as pd
        import numpy as np
        import plotly.express as px

        st.write("## 🍯 甑锅生产数据分析 - 楂醅 (大楂)")
        st.markdown("---")

        # Filters
        st.sidebar.markdown("### 筛选条件")
        try:
            workshops = get_unique_pot_production_values(db_url, "workshop_name")
        except Exception as e:
            st.error(f"Error loading filters: {e}")
            workshops = []
        
        # Default workshops - empty by default
        sel_ws = st.sidebar.multiselect("车间", workshops, default=[], key="ppa_ws")
        
        today = datetime.date.today()
        default_start = datetime.date(2025, 9, 1)
        default_end = datetime.date(2025, 12, 14)
        start_date = st.sidebar.date_input("开始日期", default_start, key="ppa_start")
        end_date = st.sidebar.date_input("结束日期", default_end, key="ppa_end")

        # Shift selector
        st.sidebar.markdown("### 排次选择")
        from sqlalchemy import create_engine, text
        
        # Get available shifts from workshop_schedule table
        engine = create_engine(db_url)
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT DISTINCT shift_number 
                FROM workshop_schedule 
                WHERE shift_number IS NOT NULL 
                ORDER BY shift_number
            """))
            available_shifts = [row[0] for row in result]
        
        shift_options = ["不选择(按总体时间范围)"] + [f"第{shift}排次" for shift in available_shifts]
        selected_shift_option = st.sidebar.selectbox("选择排次", shift_options, key="ppa_shift")
        
        # Parse selected shift number
        selected_shift = None
        if selected_shift_option != "不选择(按总体时间范围)":
            # Extract shift number from string like "第1排次"
            import re
            match = re.search(r'\d+', selected_shift_option)
            if match:
                selected_shift = int(match.group())

        # Use session state to persist analysis state
        if 'ppa_analysis_started' not in st.session_state:
            st.session_state.ppa_analysis_started = False
            
        if st.sidebar.button("查询/重置", key="ppa_reset"):
             st.session_state.ppa_analysis_started = False
             st.rerun()

        # Initialize df as empty
        df = pd.DataFrame()

        # --- 1. Fetch & Prepare Data (Conditional) ---
        # Only fetch if analysis has started
        if st.session_state.ppa_analysis_started:
            with st.spinner("正在加载数据..."):
                # If shift is selected, fetch shift date ranges for each workshop
                shift_date_ranges = {}
                if selected_shift is not None:
                    with engine.connect() as conn:
                        result = conn.execute(text("""
                            SELECT workshop_name, start_date, end_date 
                            FROM workshop_schedule 
                            WHERE shift_number = :shift_num
                        """), {"shift_num": selected_shift})
                        for row in result:
                            workshop_name, shift_start, shift_end = row
                            shift_date_ranges[workshop_name] = (shift_start, shift_end)
                    
                    st.info(f"已选择第{selected_shift}排次，将按各车间的排次日期范围筛选数据")
                
                # Fetch data based on shift or overall date range
                if selected_shift is not None and shift_date_ranges:
                    # Fetch data for each workshop separately and combine
                    all_dfs = []
                    for workshop_name, (shift_start, shift_end) in shift_date_ranges.items():
                        if sel_ws and workshop_name not in sel_ws:
                            continue  # Skip if workshop filter is applied and this workshop is not selected
                        
                        workshop_df = get_pot_production_data(
                            db_url,
                            workshop=[workshop_name],
                            start_date=shift_start,
                            end_date=shift_end,
                            limit=None
                        )
                        all_dfs.append(workshop_df)
                    
                    raw_df = pd.concat(all_dfs, ignore_index=True) if all_dfs else pd.DataFrame()
                else:
                    # Use overall date range
                    raw_df = get_pot_production_data(
                        db_url,
                        workshop=sel_ws,
                        start_date=start_date,
                        end_date=end_date,
                        limit=None
                    )
                
                # Filter for "大楂"
                if not raw_df.empty:
                     # Ensure zaopei_category exists
                    if 'zaopei_category' in raw_df.columns:
                        df = raw_df[raw_df['zaopei_category'] == '大楂'].copy()
                    else:
                        df = pd.DataFrame()
                else:
                    df = pd.DataFrame()

        if not df.empty:
            # Calculate Durations (in Minutes)
            # Calculate Durations (in Minutes)
            # Removed '配料时长' and '圆汽时长' as requested
            duration_pairs = [
                ('load_start_time', 'load_end_time', '装甑时长'),
                ('head_start_time', 'head_end_time', '酒头时长'),
                ('level1_start_time', 'level1_end_time', '一级酒时长'),
                ('level2_start_time', 'level2_end_time', '二级酒时长'),
                ('level3_start_time', 'level3_end_time', '三级酒时长'),
                ('tail_start_time', 'tail_end_time', '酒尾时长'),
                ('steam_start_time', 'steam_end_time', '蒸煮时长'),
                ('water_start_time', 'water_end_time', '打量水时长'),
            ]
            
            for start_col, end_col, dur_name in duration_pairs:
                if start_col in df.columns and end_col in df.columns:
                    df[start_col] = pd.to_datetime(df[start_col], errors='coerce')
                    df[end_col] = pd.to_datetime(df[end_col], errors='coerce')
                    df[dur_name] = (df[end_col] - df[start_col]).dt.total_seconds() / 60

            # Calculate Ratios
            cols_for_ratio = ['jiupei_qty', 'grain_qty', 'husk_qty']
            for c in cols_for_ratio:
                df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0)
            
            df['total_material'] = df['jiupei_qty'] + df['grain_qty'] + df['husk_qty']
            df['酒醅占比'] = df.apply(lambda r: (r['jiupei_qty'] / r['total_material'] * 100) if r['total_material'] > 0 else 0, axis=1)
            df['粉粮占比'] = df.apply(lambda r: (r['grain_qty'] / r['total_material'] * 100) if r['total_material'] > 0 else 0, axis=1)
            df['稻壳占比'] = df.apply(lambda r: (r['husk_qty'] / r['total_material'] * 100) if r['total_material'] > 0 else 0, axis=1)

            # --- Pre-analysis Abnormal Data Check (Displayed ABOVE Button) ---
            with st.expander("🔍 异常数据概览 (分析前)", expanded=False):
                # Check Level 1 Duration > 45
                if '一级酒时长' in df.columns:
                    abnormal_l1 = df[df['一级酒时长'] > 45]
                    if not abnormal_l1.empty:
                        st.warning(f"发现 **{len(abnormal_l1)}** 条 '一级酒时长 > 45' 的记录：")
                        cols_show = ['workshop_name', 'production_date', 'pot_no', 'level1_start_time', 'level1_end_time', '一级酒时长']
                        cols_show = [c for c in cols_show if c in df.columns]
                        
                        disp_l1 = abnormal_l1[cols_show].copy()
                        disp_l1 = disp_l1.rename(columns={
                            'workshop_name': '车间', 'production_date': '日期', 'pot_no': '甑号',
                            'level1_start_time': '一级酒开始时间', 'level1_end_time': '一级酒结束时间'
                        })
                        st.dataframe(disp_l1, use_container_width=True)
                    else:
                        st.success("✓ 无 '一级酒时长 > 45' 异常记录")

                # Check Steam Duration > 80
                if '蒸煮时长' in df.columns:
                    abnormal_steam = df[df['蒸煮时长'] > 80]
                    if not abnormal_steam.empty:
                        st.warning(f"发现 **{len(abnormal_steam)}** 条 '蒸煮时长 > 80' 的记录：")
                        cols_show_s = ['workshop_name', 'production_date', 'pot_no', 'steam_start_time', 'steam_end_time', '蒸煮时长']
                        cols_show_s = [c for c in cols_show_s if c in df.columns]
                        
                        disp_s = abnormal_steam[cols_show_s].copy()
                        disp_s = disp_s.rename(columns={
                            'workshop_name': '车间', 'production_date': '日期', 'pot_no': '甑号',
                            'steam_start_time': '蒸煮开始时间', 'steam_end_time': '蒸煮结束时间'
                        })
                        st.dataframe(disp_s, use_container_width=True)
                    else:
                        st.success("✓ 无 '蒸煮时长 > 80' 异常记录")

        # Button to trigger analysis
        if st.button("开始分析", key="ppa_btn"):
            st.session_state.ppa_analysis_started = True
            st.rerun() # Rerun to trigger data load

        
        if st.session_state.ppa_analysis_started and not df.empty:
            st.success(f"找到 {len(df)} 条楂醅(大楂)记录 (分析中...)")
            
            # --- Data Filtering (System Common Sense) ---
            with st.expander("数据过滤规则 (系统常识)", expanded=False):
                st.markdown("""
                **以下数据将被视为异常数据并排除：**
                - 装甑效率 < 80
                    - 酒醅 < 700, 粉粮 < 200, 稻壳 < 40
                    - 装甑高度: < 700 或 > 1100
                    - 装甑层数: < 20 或 > 50
                    - 装甑时长: < 20 或 > 70

                    - 酒头时长 > 20
                    - 一级酒时长 > 45
                    - 二级酒时长 > 40
                    - 三级酒时长 <= 0
                    - 酒尾时长: <= 0 或 > 80
                    - 蒸煮时长 > 80
                    - 打量水时长 > 25
                    - 焖料时长 > 12
                    """)

                # Apply Filters by Nullifying Invalid Values
                # Instead of dropping rows, we set invalid field values to NaN
                # This allows different metrics to have different valid sample sizes
                
                initial_count = len(df)
                nullification_stats = {}
                
                # 1. Efficiency
                if 'efficiency' in df.columns:
                    invalid_mask = df['efficiency'] < 80
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, 'efficiency'] = np.nan
                        nullification_stats['装甑效率 < 80'] = count
                
                # 2. Qtys
                if 'jiupei_qty' in df.columns:
                    invalid_mask = df['jiupei_qty'] < 700
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, 'jiupei_qty'] = np.nan
                        nullification_stats['酒醉 < 700'] = count
                        
                if 'grain_qty' in df.columns:
                    invalid_mask = df['grain_qty'] < 200
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, 'grain_qty'] = np.nan
                        nullification_stats['粉粮 < 200'] = count
                        
                if 'husk_qty' in df.columns:
                    invalid_mask = df['husk_qty'] < 40
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, 'husk_qty'] = np.nan
                        nullification_stats['稻壳 < 40'] = count

                # 3. Specs
                if 'pot_height' in df.columns:
                    invalid_mask = (df['pot_height'] < 700) | (df['pot_height'] > 1100)
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, 'pot_height'] = np.nan
                        nullification_stats['装甑高度 < 700 或 > 1100'] = count
                        
                if 'pot_layers' in df.columns:
                    invalid_mask = (df['pot_layers'] < 20) | (df['pot_layers'] > 50)
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, 'pot_layers'] = np.nan
                        nullification_stats['装甑层数 < 20 或 > 50'] = count
                
                # 4. Durations
                # Removed '配料时长' filter
                
                if '装甑时长' in df.columns:
                    invalid_mask = (df['装甑时长'] < 20) | (df['装甑时长'] > 70)
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, '装甑时长'] = np.nan
                        nullification_stats['装甑时长 < 20 或 > 70'] = count
                    
                if '酒头时长' in df.columns:
                    invalid_mask = df['酒头时长'] > 20
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, '酒头时长'] = np.nan
                        nullification_stats['酒头时长 > 20'] = count
                    
                if '一级酒时长' in df.columns:
                    invalid_mask = df['一级酒时长'] > 45
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, '一级酒时长'] = np.nan
                        nullification_stats['一级酒时长 > 45'] = count
                    
                if '二级酒时长' in df.columns:
                    invalid_mask = df['二级酒时长'] > 40
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, '二级酒时长'] = np.nan
                        nullification_stats['二级酒时长 > 40'] = count
                    
                if '三级酒时长' in df.columns:
                    invalid_mask = df['三级酒时长'] <= 0
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, '三级酒时长'] = np.nan
                        nullification_stats['三级酒时长 <= 0'] = count
                    
                if '酒尾时长' in df.columns:
                    invalid_mask = (df['酒尾时长'] <= 0) | (df['酒尾时长'] > 80)
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, '酒尾时长'] = np.nan
                        nullification_stats['酒尾时长 <= 0 或 > 80'] = count
                    
                if '蒸煮时长' in df.columns:
                    invalid_mask = df['蒸煮时长'] > 80
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, '蒸煮时长'] = np.nan
                        nullification_stats['蒸煮时长 > 80'] = count
                    
                if '打量水时长' in df.columns:
                    invalid_mask = df['打量水时长'] > 25
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, '打量水时长'] = np.nan
                        nullification_stats['打量水时长 > 25'] = count

                if '焖料时长' in df.columns:
                    invalid_mask = df['焖料时长'] > 12
                    count = invalid_mask.sum()
                    if count > 0:
                        df.loc[invalid_mask, '焖料时长'] = np.nan
                        nullification_stats['焖料时长 > 12'] = count
                
                # Display nullification statistics
                if nullification_stats:
                    total_nullified = sum(nullification_stats.values())
                    with st.expander(f"⚠️ 已将 {total_nullified} 个异常字段值设为NaN (不参与计算) - 点击查看详情", expanded=True):
                        st.write(f"**总记录数**: {initial_count} (保持不变)")
                        st.write("**各规则无效化数量:**")
                        for rule, count in nullification_stats.items():
                            st.write(f"- {rule}: **{count}** 个字段值")
                        st.info("💡 说明：这些字段值已被设为 NaN，在后续的平均值计算中会被自动忽略。记录本身保留，其他有效字段仍参与计算。")
                else:
                    st.success(f"数据质量良好，所有字段值均符合规则 (共 {initial_count} 条记录)。")

            metrics_to_agg = {
                'efficiency': '装甑效率',
                'jiupei_qty': '酒醅',
                'grain_qty': '粉粮',
                'husk_qty': '稻壳',
                '酒醅占比': '酒醅占比(%)',
                '粉粮占比': '粉粮占比(%)',
                '稻壳占比': '稻壳占比(%)',
                'pot_height': '装甑高度',
                'pot_layers': '装甑层数'
            }
            
            # Add durations to aggregation list
            for _, _, dur_name in duration_pairs:
                    metrics_to_agg[dur_name] = dur_name
            
            # Group by Workshop
            # Calculate mean
            # Ensure all cols exist
            valid_agg_cols = [c for c in metrics_to_agg.keys() if c in df.columns]
            agg_df = df.groupby('workshop_name')[valid_agg_cols].mean().reset_index()
            
            # Calculate count
            count_df = df.groupby('workshop_name').size().reset_index(name='记录数')
            
            # Merge
            display_df = agg_df.merge(count_df, on='workshop_name')
            
            # Round
            display_df = display_df.round(2)
            
            # Rename columns
            display_df = display_df.rename(columns={'workshop_name': '车间'})
            display_df = display_df.rename(columns=metrics_to_agg)
            
            # Reorder: Workshop, Count, Efficiency, Materials, Ratios, Loading, Durations
            ordered_cols = ['车间', '记录数', '装甑效率', '酒醅', '粉粮', '稻壳', '酒醅占比(%)', '粉粮占比(%)', '稻壳占比(%)', '装甑高度', '装甑层数']
            # Append durations in order
            duration_names = [p[2] for p in duration_pairs]
            ordered_cols.extend(duration_names)
            
            # Select valid columns
            final_cols = [c for c in ordered_cols if c in display_df.columns]
            display_df = display_df[final_cols]
            
            st.write("### 车间对比列表")
            st.dataframe(display_df, use_container_width=True)

            # --- Weekly Trend Analysis for Selected Workshop ---
            st.markdown("---")
            st.write("### 📊 车间参数趋势分析 (7天周期)")
            
            # Get unique workshops from the filtered data
            available_workshops = df['workshop_name'].unique().tolist()
            
            if available_workshops:
                selected_workshop = st.selectbox(
                    "选择车间查看趋势",
                    available_workshops,
                    key="trend_ws_select"
                )
                
                if selected_workshop:
                    # Filter data for selected workshop
                    ws_df = df[df['workshop_name'] == selected_workshop].copy()
                    
                    # Add production_date as datetime if not already
                    if 'production_date' in ws_df.columns:
                        ws_df['production_date'] = pd.to_datetime(ws_df['production_date'], errors='coerce')
                        
                        # Create 7-day period grouping
                        ws_df = ws_df.sort_values('production_date')
                        min_date = ws_df['production_date'].min()
                        ws_df['week_period'] = ((ws_df['production_date'] - min_date).dt.days // 7)
                        
                        # Calculate week start date for each record
                        ws_df['week_start_date'] = min_date + pd.to_timedelta(ws_df['week_period'] * 7, unit='D')
                        
                        # Metrics to plot (same as aggregation)
                        trend_metrics = list(metrics_to_agg.keys())
                        
                        # Create trend charts in grid
                        st.write(f"#### {selected_workshop} - 各参数周度趋势")
                        
                        cols_per_row = 3
                        for i in range(0, len(trend_metrics), cols_per_row):
                            cols = st.columns(cols_per_row)
                            for j in range(cols_per_row):
                                if i + j < len(trend_metrics):
                                    metric_key = trend_metrics[i+j]
                                    metric_name = metrics_to_agg[metric_key]
                                    
                                    if metric_key in ws_df.columns:
                                        with cols[j]:
                                            # Group by week_start_date and calculate mean
                                            weekly_data = ws_df.groupby('week_start_date')[metric_key].mean().reset_index()
                                            # Sort by date to ensure correct order
                                            weekly_data = weekly_data.sort_values('week_start_date')
                                            # Format date for display
                                            weekly_data['date_label'] = weekly_data['week_start_date'].dt.strftime('%Y-%m-%d')
                                            
                                            # Create line chart
                                            fig = px.line(
                                                weekly_data,
                                                x='date_label',
                                                y=metric_key,
                                                title=f"{metric_name}",
                                                markers=True
                                            )
                                            fig.update_layout(
                                                xaxis_title="周期开始日期",
                                                yaxis_title=metric_name,
                                                showlegend=False
                                            )
                                            
                                            # Custom Y-Axis Ranges
                                            if metric_key == 'grain_qty':
                                                fig.update_yaxes(range=[220, 320])
                                            elif metric_key == 'efficiency':
                                                fig.update_yaxes(range=[88, 100])
                                                
                                            st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.warning("数据中缺少'生产日期'字段，无法进行趋势分析。")
            else:
                st.info("没有可用的车间数据。")

            # --- Box Plots ---
            st.markdown("### 数据分布分析 (箱线图)")
            with st.expander("数据分布详情", expanded=True):
                # Charts to display
                # Using metrics_to_agg which maps English col in df -> Chinese Display Name
                # We need to use English cols for plotting x='workshop_name', y=col
                
                chart_metrics = list(metrics_to_agg.keys())
                
                # Grid layout
                cols_per_row = 3
                for i in range(0, len(chart_metrics), cols_per_row):
                    cols = st.columns(cols_per_row)
                    for j in range(cols_per_row):
                        if i + j < len(chart_metrics):
                            metric_key = chart_metrics[i+j]
                            metric_name = metrics_to_agg[metric_key]
                            
                            # Use columns from original df
                            if metric_key in df.columns:
                                with cols[j]:
                                    fig = px.box(
                                        df, 
                                        x='workshop_name', 
                                        y=metric_key, 
                                        color='workshop_name',
                                        title=f"{metric_name} 分布",
                                        points="outliers"
                                    )
                                    st.plotly_chart(fig, use_container_width=True)
            # Removed the orphaned else block here
    elif analysis_type == "甑锅生产数据查询":
        from src.data.pot_production_query import get_pot_production_data, get_unique_pot_production_values
        import datetime
        import pandas as pd
        
        st.write("## 🍯 甑锅生产数据查询")
        st.markdown("---")
        
        # Filters
        st.sidebar.markdown("### 筛选条件")
        try:
            workshops = get_unique_pot_production_values(db_url, "workshop_name")
            teams = ["全部"] + get_unique_pot_production_values(db_url, "team_name")
        except Exception as e:
            st.error(f"Error loading filters: {e}")
            workshops, teams = [], ["全部"]
        
        # Default workshops (if any match "车间")
        default_ws_names = ["十一车间", "十二车间", "十三车间"]
        default_selection = []
        if workshops:
             for ws in workshops:
                 for target in default_ws_names:
                     if target in ws:
                         default_selection.append(ws)
        if not default_selection and workshops:
            # Fallback if no fuzzy match
            pass

        sel_ws = st.sidebar.multiselect("车间", workshops, default=default_selection, key="pp_ws")
        sel_team = st.sidebar.selectbox("班组", teams, key="pp_team")
        
        today = datetime.date.today()
        default_start = datetime.date(2025, 1, 1) # Specific to 2025 data as implied by filename
        start_date = st.sidebar.date_input("开始日期", default_start, key="pp_start")
        end_date = st.sidebar.date_input("结束日期", today, key="pp_end")
        
        if st.sidebar.button("查询", key="pp_query"):
            with st.spinner("正在查询数据..."):
                df = get_pot_production_data(
                    db_url,
                    workshop=sel_ws,
                    team=sel_team,
                    start_date=start_date,
                    end_date=end_date,
                    limit=None
                )
            
            if not df.empty:
                st.success(f"查询到 {len(df)} 条记录")
                
                # Calculate Durations (in Minutes)
                # List of (start_col, end_col, duration_col_name)
                duration_pairs = [
                    ('ingredient_start_time', 'ingredient_end_time', '配料时长'),
                    ('load_start_time', 'load_end_time', '装甑时长'),
                    ('head_start_time', 'head_end_time', '酒头时长'),
                    ('level1_start_time', 'level1_end_time', '一级酒时长'),
                    ('level2_start_time', 'level2_end_time', '二级酒时长'),
                    ('level3_start_time', 'level3_end_time', '三级酒时长'),
                    ('tail_start_time', 'tail_end_time', '酒尾时长'),
                    ('steam_start_time', 'steam_end_time', '蒸煮时长'),
                    ('water_start_time', 'water_end_time', '打量水时长'),
                    ('stew_start_time', 'stew_end_time', '焖料时长'),
                    ('steam_round_start_time', 'steam_round_end_time', '圆汽时长')
                ]
                
                for start_col, end_col, dur_name in duration_pairs:
                    if start_col in df.columns and end_col in df.columns:
                        # Ensure datetime
                        df[start_col] = pd.to_datetime(df[start_col], errors='coerce')
                        df[end_col] = pd.to_datetime(df[end_col], errors='coerce')
                        
                        # Calculate minutes
                        df[dur_name] = (df[end_col] - df[start_col]).dt.total_seconds() / 60
                        # Round to 1 decimal
                        df[dur_name] = df[dur_name].round(1)

                # Column translation mapping
                col_map = {
                    'create_time': '创建时间',
                    'production_date': '日期',
                    'work_order_no': '工单号',
                    'round_no': '排次',
                    'shift_mark': '班次标志',
                    'shift_name': '班次',
                    'team_name': '班组',
                    'jiupei_qty': '酒醅',
                    'grain_qty': '粉粮',
                    'husk_qty': '稻壳',
                    'pot_height': '高度',
                    'pot_layers': '层数',
                    'pressure': '压力',
                    'pot_no': '甑号',
                    'zaopei_type': '类型',
                    'zaopei_category': '大类',
                    'k1': 'K1',
                    'k2': 'K2',
                    'l1': 'L1',
                    'l2': 'L2',
                    'z': 'Z',
                    'kl_coefficient': 'KLCoefficient',
                    's12': 'S12',
                    's3': 'S3',
                    's4': 'S4',
                    'efficiency': '装甑效率',
                    'workshop_name': '车间',
                    'group_name': '小组',
                    'line_name': '产线',
                    'production_pot_no': '生产甑号',
                    'line_code': '产线编号',
                    'team_group_id': '班组小组ID',
                    'team_id': '班组ID',
                    'workshop_code': '车间编号',
                    'ingredient_start_time': '配料开始时间',
                    'ingredient_end_time': '配料结束时间',
                    'load_start_time': '装甑开始时间',
                    'load_end_time': '装甑结束时间',
                    'head_start_time': '酒头开始时间',
                    'head_end_time': '酒头结束时间',
                    'level1_start_time': '一级酒开始时间',
                    'level1_end_time': '一级酒结束时间',
                    'level2_start_time': '二级酒开始时间',
                    'level2_end_time': '二级酒结束时间',
                    'level3_start_time': '三级酒开始时间',
                    'level3_end_time': '三级酒结束时间',
                    'tail_start_time': '酒尾开始时间',
                    'tail_end_time': '酒尾结束时间',
                    'steam_start_time': '蒸煮开始时间',
                    'steam_end_time': '蒸煮结束时间',
                    'water_start_time': '打量水开始时间',
                    'water_end_time': '打量水结束时间',
                    'stew_start_time': '焖料开始时间',
                    'stew_end_time': '焖料结束时间',
                    'steam_round_start_time': '圆汽开始时间',
                    'steam_round_end_time': '圆汽结束时间'
                }
                
                # Apply renaming
                df_display = df.rename(columns=col_map)
                
                st.dataframe(df_display, use_container_width=True)
            else:
                st.info("没有找到符合条件的数据。")

    elif analysis_type == "窖池数据管理":
        st.info("窖池数据管理模块正在开发中...")

    else:
        st.info("更多分析模块即将上线...")

elif selection == "设置":
    st.write("## 设置")
    st.write("配置选项。")
