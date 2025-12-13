import requests
import json

def call_ai_analysis(context_text, system_prompt):
    """
    Call the AI model to analyze data with a specific system prompt.
    """
    api_key = "sk-rN1by65lNFFOYmXoX9Dg5w2v0YCk7YkhA1lFYKUVLODaF3Dj"
    base_url = "https://geminikey.top/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    user_prompt = f"""
    以下是待分析的数据：
    
    {context_text}
    
    请根据系统指令进行深入分析。
    """
    
    payload = {
        "model": "gemini-3-pro-preview",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.7,
        "stream": False
    }
    
    try:
        response = requests.post(base_url, headers=headers, json=payload, timeout=120)
        
        if response.status_code != 200:
            return f"AI 请求失败 (代码 {response.status_code}): {response.text[:500]}"
            
        result = response.json()
        if 'choices' in result and len(result['choices']) > 0:
            return result['choices'][0]['message']['content']
        else:
            return f"AI 返回格式异常: {json.dumps(result)}"
            
    except Exception as e:
        return f"AI 连接或分析过程出错: {str(e)}"
