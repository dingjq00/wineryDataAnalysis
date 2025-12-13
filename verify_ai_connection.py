import requests
import json

api_key = "sk-rN1by65lNFFOYmXoX9Dg5w2v0YCk7YkhA1lFYKUVLODaF3Dj"
base_url = "https://geminikey.top/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "gemini-3-pro-preview",
    "messages": [
        {"role": "user", "content": "Hello, are you online?"}
    ],
    "temperature": 0.7
}

print(f"Testing connection to {base_url}...")
try:
    response = requests.post(base_url, headers=headers, json=payload, timeout=30)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text[:200]}")
except Exception as e:
    print(f"Error: {e}")
