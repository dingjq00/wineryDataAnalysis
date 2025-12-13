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
                # --- 2. Trend Analysis (Multi-Workshop) ---
                st.subheader("2. 每日平均指标趋势 (按车间对比)")
                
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
                    # Use tabs to organize 5 charts
                    t1, t2, t3, t4, t5 = st.tabs(["酸度", "淀粉", "水分", "糖分", "酒精度"])
                    
                    tabs_map = {
                        "total_acidity": t1, "starch": t2, "moisture": t3, "sugar": t4, "alcohol": t5
                    }
                    
                    for m, tab in tabs_map.items():
                        with tab:
                            fig = px.line(
                                daily_grp, x='inspect_date', y=m, color='workshop',
                                title=f"各车间{metric_labels[m]}日均值趋势", markers=True
                            )
                            fig.update_layout(height=350, xaxis_title="检测日期", yaxis_title=metric_labels[m])
                            st.plotly_chart(fig, use_container_width=True)
                    
                else:
                    st.warning("所选车间在指定日期范围内无有效数据。")
            
                st.divider()
                
                # --- 3. Radar Chart Analysis ---
                st.subheader("3. 出池检验参数的中位数雷达图")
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
                    
                    # Compare Table
                    st.divider()
                    st.markdown("#### 📊 车间出池主要指标对比表 (中位数)")
                    comp_df = radar_stats.copy()
                    
                    # Rename columns
                    rename_map = {"workshop": "车间"}
                    rename_map.update(metric_labels)
                    comp_df = comp_df.rename(columns=rename_map)
                    
                    display_cols = ["车间"] + list(metric_labels.values())
                    comp_df = comp_df[display_cols]
                    
                    # Create format dict
                    format_dict = {label: "{:.2f}" for label in metric_labels.values()}
                    
                    st.dataframe(
                        comp_df.style.background_gradient(subset=list(metric_labels.values()), cmap="Greens").format(format_dict),
                        use_container_width=True,
                        hide_index=True
                    )
            
            # --- 4. Range Distribution Analysis (Flexible) ---
            st.divider()
            st.subheader("4. 区间分布与占比分析 (Range Trend)")
            
            # 1. Select Metric
            sel_metric_label = st.selectbox("选择分析指标", list(metric_labels.values()), key="pex_range_metric")
            # Reverse map
            sel_metric_key = [k for k, v in metric_labels.items() if v == sel_metric_label][0]
            
            # Filter main df for this workshop
            detail_df = df[df['workshop'] == sel_ws].copy()
            
            if not detail_df.empty:
                # 2. Bins Config
                c_bin1, c_bin2 = st.columns([1, 1])
                with c_bin1:
                    n_bins = st.number_input(f"{sel_metric_label} 分段数量", min_value=3, max_value=20, value=8, key="pex_bins")
                
                # Create bins
                # Auto calc range or standard? Auto for now.
                s_min = detail_df[sel_metric_key].min()
                s_max = detail_df[sel_metric_key].max()
                
                # Add buffer
                if s_min == s_max: s_max += 1.0
                bins = np.linspace(s_min, s_max, n_bins + 1)
                
                # Cut
                detail_df['range_grp'] = pd.cut(detail_df[sel_metric_key], bins=bins)
                
                # Prepare Agg Table
                dist_stats = detail_df['range_grp'].value_counts().sort_index().reset_index()
                dist_stats.columns = ['range', 'count']
                dist_stats['proportion'] = (dist_stats['count'] / dist_stats['count'].sum() * 100).round(1)
                
                # Format interval string
                def fmt_interval(i):
                    return f"{i.left:.2f} - {i.right:.2f}"
                dist_stats['range_label'] = dist_stats['range'].apply(fmt_interval)
                
                # Display Distribution Table with Multi-Select
                c_tbl, c_chart = st.columns([1, 1])
                with c_tbl:
                    st.markdown(f"**{sel_metric_label} 区间分布表 (可通过多选下方行进行筛选)**")
                    evt_ranges = st.dataframe(
                        dist_stats[['range_label', 'count', 'proportion']],
                        use_container_width=True,
                        hide_index=True,
                        selection_mode="multi-row",
                        on_select="rerun",
                        key="pex_range_select"
                    )
                with c_chart:
                    fig_pie = px.pie(dist_stats, values='count', names='range_label', title=f"{sel_metric_label} 分布占比")
                    st.plotly_chart(fig_pie, use_container_width=True)
                
                # Handle Range Selection
                selected_rows = evt_ranges.selection.get("rows", [])
                
                selected_ranges = []
                if selected_rows:
                    labels = []
                    for idx in selected_rows:
                        # Map back to range values via dist_stats (sorted by index same as display)
                        label = dist_stats.iloc[idx]['range_label']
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
                        filter_label = ", ".join(labels)
                        st.info(f"👉 已根据选择的 **{len(selected_ranges)}** 个区间筛选下方的趋势图与列表: {filter_label}")
                
                # --- Filter logic for Trend ---
                # Apply filter to detail_df for trend plotting
                if selected_ranges:
                    mask = pd.Series(False, index=detail_df.index)
                    for (r_min, r_max) in selected_ranges:
                        sub_mask = (detail_df[sel_metric_key] >= r_min) & (detail_df[sel_metric_key] <= r_max)
                        mask = mask | sub_mask
                    detail_df = detail_df[mask]
                    
                    # Trend Chart for Selected Range
                    daily_counts = detail_df.groupby('inspect_date').size().reset_index(name='count')
                    # We might want Proportion? 
                    # Calculating proportion of selected range vs Total daily count requires original df.
                    
                    # Get Total Daily
                    total_daily = df[df['workshop'] == sel_ws].groupby('inspect_date').size().reset_index(name='total')
                    merged = pd.merge(total_daily, daily_counts, on='inspect_date', how='left').fillna(0)
                    merged['prop'] = (merged['count'] / merged['total'] * 100).round(1)
                    merged = merged.sort_values('inspect_date')
                    
                    st.markdown(f"##### 📅 {sel_metric_label} 所选区间每日占比趋势")
                    fig_t = px.bar(
                        merged, x='inspect_date', y='prop', text='prop',
                        title=f"{sel_metric_label} (所选区间) 每日占比趋势",
                        labels={'prop': '占比 (%)', 'inspect_date': '日期'}
                    )
                    fig_t.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
                    fig_t.update_layout(height=350, yaxis_range=[0, 110])
                    st.plotly_chart(fig_t, use_container_width=True)
                    
                    # --- 5. Correlation Analysis (Interactive) ---
                    # Only show if filtered or always? Let's show always for filtered data context or all data
                    # Logic: If filtered, show correlation valid for that range? 
                    # Usually correlation is interesting on the SUBSET.
                    
                    st.markdown(f"##### 🔗 {sel_metric_label} 关联因子分析 (Correlation)")
                    # Metrics to correlate against
                    # Exclude current metric? No, include all 5 to see interactions.
                    
                    if len(detail_df) > 5:
                        valid_corr_cols = [c for c in metrics if c in detail_df.columns]
                        corr_df = detail_df[valid_corr_cols].corr()
                        
                        # Rename
                        corr_disp = corr_df.rename(index=metric_labels, columns=metric_labels)
                        
                        c_h, c_s = st.columns([1, 1.5])
                        with c_h:
                            fig_c = px.imshow(
                                corr_disp, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                                title=f"相关性热力图 (基于筛选数据 N={len(detail_df)})"
                            )
                            fig_c.update_layout(height=400)
                            st.plotly_chart(fig_c, use_container_width=True)
                            
                        with c_s:
                            # Scatter: Current Metric vs Others
                            # Tabs for others
                            other_metrics = [m for m in metrics if m != sel_metric_key]
                            if other_metrics:
                                tabs_scat = st.tabs([metric_labels[m] for m in other_metrics])
                                for i, m_other in enumerate(other_metrics):
                                    with tabs_scat[i]:
                                        fig_sc = px.scatter(
                                            detail_df, x=sel_metric_key, y=m_other,
                                            trendline="ols",
                                            title=f"{metric_labels[sel_metric_key]} vs {metric_labels[m_other]}",
                                            labels=metric_labels
                                        )
                                        st.plotly_chart(fig_sc, use_container_width=True)
                    else:
                        st.info("数据量不足，无法进行关联分析。")

            # Data Table
            st.divider()
            st.markdown("#### 📝 出池详细数据列表")
            cols_show = ['inspect_date', 'team', 'pit_no', 'layer'] + metrics
            cols_show = [c for c in cols_show if c in detail_df.columns]
            
            # Rename
            dt_map = {'inspect_date': '日期', 'team': '班组', 'pit_no': '窖号', 'layer': '层次'}
            dt_map.update(metric_labels)
            
            disp_data = detail_df[cols_show].sort_values('inspect_date', ascending=False).rename(columns=dt_map)
            st.dataframe(disp_data, use_container_width=True)

