import os
from openai import OpenAI

def analyze_root_causes(api_key, alerts_df):
    """
    Uses OpenAI-compatible client (for Gemini via Proxy) to analyze root causes.
    """
    if alerts_df.empty:
        return "暂无数据可供分析。"
        
    # Configure Client
    # DeepSeek Official API (or compatible proxy)
    # Defaulting to official endpoint.
    base_url = "https://api.deepseek.com"
    
    client = OpenAI(
        api_key=api_key,
        base_url=base_url
    )
    
    # Construct prompt
    records = []
    for _, row in alerts_df.iterrows():
        records.append(f"- Alert: {row['alert_parameter']}. Details: {row['alert_content']}. Handled: {row['handle_content']}")
        
    context = "\n".join(records)
    
    prompt = f"""
    You are an expert industrial data analyst for a winery. 
    Analyze the following list of recent machine alert logs for a specific workshop.
    
    Logs:
    {context}
    
    Task:
    1. Identify the TOP 3 most frequent root causes of these alerts.
    2. For each cause, provide a detailed analysis of why it might be happening and suggest potential preventive measures.
    3. Output in Markdown format.
    
    Response Language: Chinese (Simplified).
    """
    
    try:
        # User requested DeepSeek V3.2
        # Official model name is usually 'deepseek-chat' or 'deepseek-reasoner'.
        # We will try 'deepseek-chat' which points to the latest V3 usually.
        
        response = client.chat.completions.create(
            model="deepseek-reasoner", 
            messages=[
                {"role": "system", "content": "You are a helpful industrial analyst."},
                {"role": "user", "content": prompt}
            ],
            stream=False
        )
        
        return response.choices[0].message.content
             
    except Exception as e:
        return f"AI 分析失败: {e}。请检查 DeepSeek Base URL 和 API Key。"

def generate_comparison_report(api_key, stats_data):
    """
    Generates a multi-workshop comparison report using DeepSeek Reasoner.
    """
    from openai import OpenAI
    
    # Configure Client (DeepSeek)
    base_url = "https://api.deepseek.com"
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    # Prepare Data Context
    summary_txt = stats_data['summary'].to_string(index=False)
    
    # Top 3 causes per workshop
    causes_df = stats_data['top_causes']
    top_causes_txt = ""
    if not causes_df.empty:
        for workshop in causes_df['workshop'].unique():
            w_df = causes_df[causes_df['workshop'] == workshop].head(3)
            top_causes_txt += f"\nWorkshop: {workshop}\n{w_df.to_string(index=False)}\n"
            
    prompt = f"""
    You are an expert industrial data analyst.
    Please produce a "Multi-Workshop Alert Comparison Report" based on the following data.
    
    Data 1: Total Alert Summary
    {summary_txt}
    
    Data 2: Top 3 Alert Causes per Workshop
    {top_causes_txt}
    
    Report Requirements:
    1. **Overall Trend**: Compare the workshops. Identify which has the most/least alerts.
    2. **Workshop Analysis**: For each workshop, analyze its top causes.
    3. **Systemic Synthesis**: Are there common issues across multiple workshops? (e.g. "Data Integrity", "Operation", "Equipment").
    4. **Recommendations**: Top level suggestions.
    
    Format: Markdown. Language: Chinese (Simplified).
    Use a professional tone similar to an audit report.
    """
    
    try:
        response = client.chat.completions.create(
            model="deepseek-reasoner",
            messages=[
                {"role": "system", "content": "You are a helpful industrial analyst."},
                {"role": "user", "content": prompt}
            ],
            stream=False
        )
        return response.choices[0].message.content
        
    except Exception as e:
        return f"对比报告生成失败: {e}"

def generate_comparison_report_v2(api_key, stats_data, weekly_stats):
    """
    Generates a multi-workshop comparison report V2 (Weekly Format) using DeepSeek Reasoner.
    """
    from openai import OpenAI
    import pandas as pd
    
    # Configure Client (DeepSeek)
    base_url = "https://api.deepseek.com"
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    # 1. Format Weekly Data Table for Context
    # We need to present the data so the LLM can reconstruct the "Time | Workshop | Growth ..." table.
    # Let's create a combined string representation.
    weekly_context = "Weekly Alert Counts & Growth:\n"
    if isinstance(weekly_stats, dict) and not weekly_stats['counts'].empty:
        counts = weekly_stats['counts']
        growth = weekly_stats['growth']
        
        # Header
        workshops = counts.columns.tolist()
        weekly_context += f"Time | " + " | ".join([f"{w} (Count) | {w} (Growth)" for w in workshops]) + "\n"
        
        for index, row in counts.iterrows():
            line = f"{index} | "
            for w in workshops:
                c = row[w]
                g = growth.loc[index, w]
                line += f"{c} | {g} | "
            weekly_context += line + "\n"
    else:
        weekly_context = "No weekly data available."

    # 2. Top Causes
    causes_df = stats_data['top_causes']
    top_causes_txt = ""
    if not causes_df.empty:
        for workshop in causes_df['workshop'].unique():
            w_df = causes_df[causes_df['workshop'] == workshop].head(3)
            top_causes_txt += f"\nWorkshop: {workshop}\n{w_df.to_string(index=False)}\n"
            
    prompt = f"""
    你是一位专业的工业数据分析师。
    请根据以下数据生成一份《多车间报警对比报告》。
    
    **输入数据**:
    
    [周度趋势]
    {weekly_context}
    
    [各车间 Top 3 报警及原因]
    {top_causes_txt}
    
    **严格约束**:
    1. **禁止输出思考过程**：DeepSeek的思考过程（Chain of Thought）可能会出现在返回结果中，请尽量保持最终结果的纯净。
    2. **不仅限于指标**：对报警原因进行归类分析（例如将“高温”归因为“温控系统故障”），但**必须基于提供的 Input Data (Top 3 Causes)**。
    3. **禁止扩展/幻想**：不要猜测数据中不存在的设备或工艺问题。如果数据未体现，不要编造。
    4. **语言**：必须使用**简体中文**。
    
    **输出格式要求**:
    
    # [标题] (例如：酿酒多车间报警对比分析报告)
    
    # 一、预警分析概览
    
    # (一) 车间分析 (分组)
    
    1. **整体趋势**: 
       - 描述报警数量的增减趋势。
       - 指出表现最好和最差的车间。
       
    table:
    | 时间 | { ' | '.join([f"{w} | {w} 环比" for w in workshops]) } |
    |---|---|---|...|
    (使用提供的周度趋势数据填充此表。环比请格式化为百分比。)
    
    2. **根因分析 (聚合)**:
    - **不要直接列出指标名称。**
    - **必须将指标归纳为核心根因 (Reason)。**
    
    table:
    | 排名 | 车间 A | | 车间 B | | ...
    |---|---|---|---|---|...
    | | 核心根因 (Reason) | 分析 | 核心根因 (Reason) | 分析 | ...
    | 1 | [例如：温控系统异常] | [详情：导致了'High Temp'等报警...] | ... | ...
    | 2 | ... | ... | ... | ...
    
    (以 *Reason* 作为分类维度。仅使用数据中存在的依据。)
    """
    
    try:
        response = client.chat.completions.create(
            model="deepseek-reasoner",
            messages=[
                {"role": "system", "content": "You are a helpful industrial analyst. Do not output thinking process."},
                {"role": "user", "content": prompt}
            ],
            stream=False
        )
        content = response.choices[0].message.content
        
         # Post-processing to remove <think> tags if present/exposed by API
        import re
        clean_content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
        return clean_content
        
    except Exception as e:
        return f"对比报告生成失败: {e}"

def generate_comparison_report_gemini(api_key, stats_data, weekly_stats):
    """
    Generates a multi-workshop comparison report using Gemini Pro 3 (via OpenAI-compatible Proxy).
    Targeting 'gemini-3-pro-preview'.
    """
    from openai import OpenAI
    import pandas as pd
    
    # Configure Client (OpenAI-Compatible Proxy)
    # User provided: https://geminikey.top/v1
    base_url = "https://geminikey.top/v1"
    model_name = "gemini-3-pro-preview"
    
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    # 1. Format Context (Same logic as V2)
    weekly_context = "Weekly Alert Counts & Growth:\n"
    if isinstance(weekly_stats, dict) and not weekly_stats['counts'].empty:
        counts = weekly_stats['counts']
        growth = weekly_stats['growth']
        workshops = counts.columns.tolist()
        weekly_context += f"Time | " + " | ".join([f"{w} (Count) | {w} (Growth)" for w in workshops]) + "\n"
        for index, row in counts.iterrows():
            line = f"{index} | "
            for w in workshops:
                c = row[w]
                g = growth.loc[index, w]
                line += f"{c} | {g} | "
            weekly_context += line + "\n"
    else:
        weekly_context = "No weekly data available."

    causes_df = stats_data['top_causes']
    top_causes_txt = ""
    if not causes_df.empty:
        for workshop in causes_df['workshop'].unique():
            w_df = causes_df[causes_df['workshop'] == workshop].head(3)
            top_causes_txt += f"\nWorkshop: {workshop}\n{w_df.to_string(index=False)}\n"
            
    prompt_text = f"""
    你是一位专业的工业数据分析师。
    请根据以下数据生成一份《多车间报警对比报告》。
    
    **输入数据**:
    
    [周度趋势]
    {weekly_context}
    
    [各车间 Top 3 报警及原因]
    {top_causes_txt}
    
    **严格约束**:
    1. **禁止输出思考过程**：不要包含 <think> 标签或任何推理步骤，直接输出最终报告。
    2. **不仅限于指标**：对报警原因进行归类分析（例如将“高温”归因为“温控系统故障”），但**必须基于提供的 Input Data**。
    3. **禁止扩展/幻想**：不要猜测数据中不存在的设备或工艺问题。如果数据未体现，不要编造。
    4. **语言**：必须使用**简体中文**。
    
    **输出格式要求**:
    
    # [标题] (例如：酿酒多车间报警对比分析报告)
    
    # 一、预警分析概览
    
    # (一) 车间分析 (分组)
    
    1. **整体趋势**: 
       - 描述报警数量的增减趋势。
       - 指出表现最好和最差的车间。
       
    table:
    | 时间 | { ' | '.join([f"{w} | {w} 环比" for w in workshops]) } |
    |---|---|---|...|
    (使用提供的周度趋势数据填充此表。环比请格式化为百分比。)
    
    2. **根因分析 (聚合)**:
    - **不要直接列出指标名称。**
    - **必须将指标归纳为核心根因 (Reason)。**
    
    table:
    | 排名 | 车间 A | | 车间 B | | ...
    |---|---|---|---|---|...
    | | 核心根因 (Reason) | 分析 | 核心根因 (Reason) | 分析 | ...
    | 1 | [例如：温控系统异常] | [详情：导致了'High Temp'等报警...] | ... | ...
    | 2 | ... | ... | ... | ...
    
    (以 *Reason* 作为分类维度。仅使用数据中存在的依据。)
    """
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful industrial analyst. Do not output thinking process."},
                {"role": "user", "content": prompt_text}
            ],
            stream=False
        )
        content = response.choices[0].message.content
        
        # Post-processing to remove <think> tags if present
        import re
        clean_content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
        
        return clean_content
        
    except Exception as e:
        return f"Gemini 报告生成失败: {e}"

def analyze_root_causes_gemini(api_key, alerts_df):
    """
    Uses OpenAI-compatible client (Gemini Pro 3) to analyze root causes.
    """
    from openai import OpenAI
    
    if alerts_df.empty:
        return "暂无数据可供分析。"
        
    base_url = "https://geminikey.top/v1"
    model_name = "gemini-3-pro-preview"
    
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    records = []
    for _, row in alerts_df.iterrows():
        records.append(f"- Alert: {row['alert_parameter']}. Details: {row['alert_content']}. Handled: {row['handle_content']}")
        
    context = "\n".join(records)
    
    prompt = f"""
    You are an expert industrial data analyst for a winery. 
    Analyze the following list of recent machine alert logs.
    
    Logs:
    {context}
    
    Task:
    1. Identify the TOP 3 most frequent root causes of these alerts.
    2. For each cause, provide a detailed analysis of why it might be happening and suggest potential preventive measures.
    3. Output in Markdown format.
    
    Response Language: Chinese (Simplified).
    """
    
    try:
        response = client.chat.completions.create(
            model=model_name, 
            messages=[
                {"role": "system", "content": "You are a helpful industrial analyst."},
                {"role": "user", "content": prompt}
            ],
            stream=False
        )
        
        return response.choices[0].message.content
             
    except Exception as e:
        return f"AI 分析失败: {e}"

def analyze_handling_content(api_key, details_df, history_df=None):
    """
    Uses Gemini Pro 3 to classify handling content and compare with 7-day history.
    """
    from openai import OpenAI
    
    if details_df.empty:
        return "暂无数据可供分析。"
        
    base_url = "https://geminikey.top/v1"
    model_name = "gemini-3-pro-preview"
    
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    # 1. Prepare Current Context
    records = []
    current_valid = details_df.dropna(subset=['handle_content'])
    for _, row in current_valid.head(50).iterrows():
        # Include alert_time for temporal analysis
        records.append(f"- [{row['alert_time']}] [{row['alert_parameter']}] 当前处理: {row['handle_content']}")
    
    current_context = "\n".join(records) if records else "无有效当前数据。"

    # 2. Prepare History Context (Last 7 Days)
    history_context = "无历史数据对比。"
    if history_df is not None and not history_df.empty:
        h_records = []
        history_valid = history_df.dropna(subset=['handle_content'])
        # Limit history to represent the trend without token overflow
        for _, row in history_valid.head(50).iterrows():
            h_records.append(f"- [{row['alert_time']}] 历史处理: {row['handle_content']}")
        history_context = "\n".join(h_records)
    
    prompt = f"""
    你是一位酿酒车间的数据分析专家。
    请对比分析【当前报警处理记录】与【过去7天历史记录】。
    
    【当前记录列表】 (包含时间戳):
    {current_context}
    
    【历史记录列表】 (最近7天对比):
    {history_context}
    
    任务:
    1. **归类分析**: 分析当前记录，总结导致报警的共性【异常原因】(Abnormal Causes)。
    2. **量化统计 (重要)**:
       - **占比 (%)**: 计算每种异常原因在当前记录中的占比。
       - **分阶段统计**: 以 **3天** 为一个阶段，统计每种原因在各阶段的发生数量。
    3. **趋势对比**: 
       - 对比历史数据，判断该类异常是在**恶化**、**持平**还是**好转**？
    4. **改进建议**: 针对当前核心问题给出建议。
    
    输出格式 (Markdown 表格):
    
    ### 🛡️ 处理原因归类与趋势分析表
    
    | 异常原因 | 现象描述 | 占比 (%) | 分阶段统计 (近3天/前3天...) | 趋势判定 | 改进建议 |
    |---|---|---|---|---|---|
    | [原因A] | [简述] | [XX]% | • [阶段1: N次]<br>• [阶段2: M次]<br>• [阶段3: 0次] | [好转/恶化] | [建议] |
    | ... | ... | ... | ... | ... | ... |
    
    **总结**: [整体评价：最近一周的情况是更好了还是更糟了？]
    
    注意：
    - 必须输出 Markdown 表格。
    - "分阶段统计" 请务必使用 **无序列表样式**，每行以 `• ` 开头，并使用 `<br>` 进行换行，使其看起来更直观。
    - 语言：简体中文。
    - 禁止 <think> 标签。
    """
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful industrial analyst. Do not output thinking process."},
                {"role": "user", "content": prompt}
            ],
            stream=False
        )
        content = response.choices[0].message.content
        
        # Cleanup thinking tags if any
        import re
        clean_content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
        return clean_content
        
    except Exception as e:
        return f"处理原因智能分析失败: {e}"
    
    context = "\n".join(records)
    
    prompt = f"""
    你是一位专业的工业数据分析师。
    分析以下车间报警日志：
    {context}
    
    任务:
    1. 识别前3大核心根因 (Reason)。
    2. 对每个根因进行分析并给出预防建议。
    
    严格约束:
    1. 禁止输出思考过程 (Chain of Thought)。
    2. 必须使用简体中文。
    3. 严禁扩展/幻想数据。
    """
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful industrial analyst. Do not output thinking process."},
                {"role": "user", "content": prompt}
            ],
            stream=False
        )
        content = response.choices[0].message.content
        import re
        clean_content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
        return clean_content
             
    except Exception as e:
        return f"Gemini 分析失败: {e}"
