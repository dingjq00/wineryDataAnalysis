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
    
    upload_type = st.sidebar.selectbox("选择数据类型", ["报警数据", "生产数据 (开发中)", "质量数据 (开发中)"])
    
    if upload_type == "报警数据":
        st.subheader("上传报警详情数据")
        st.caption("请上传包含报警详细的标准 Excel 文件。")
        
        uploaded_file = st.file_uploader("选择Excel文件", type=['xlsx'], key="alert_uploader")
        
        if uploaded_file is not None:
            save_path = os.path.join("data/raw", uploaded_file.name)
            
            # Save file
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.success(f"文件已保存至 {save_path}")
            
            if st.button("处理并加载到数据库", key="btn_load_alert"):
                try:
                    # Use a default DB URL for now (Docker specific)
                    db_url = "postgresql://admin:password@localhost:5433/winery_db"
                    
                    with st.spinner("正在加载数据到数据库..."):
                        count = load_alert_details_from_excel(save_path, db_url)
                    
                    st.success(f"成功加载 {count} 条记录到 'alert_details' 表！")
                    
                except Exception as e:
                    st.error(f"加载数据出错: {e}")
                    
    else:
        st.info(f"{upload_type} 功能正在开发中，敬请期待。")

elif selection == "数据分析":
    st.sidebar.markdown("---")
    analysis_type = st.sidebar.radio("分析类型", ["报警详情分析", "车间报警画像", "多车间对比分析", "多车间报警统计分析", "敬请期待..."], index=3)
    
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

    else:
        st.info("更多分析模块即将上线...")

elif selection == "设置":
    st.write("## 设置")
    st.write("配置选项。")
