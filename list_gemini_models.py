import requests
import json

gemini_key = "AIzaSyDGzDp933UYJhAIx3H9zUUu61FunZ07mxo"
url = f"https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}"

try:
    response = requests.get(url)
    if response.status_code == 200:
        models = response.json().get('models', [])
        print("Available Models:")
        for m in models:
            if 'generateContent' in m.get('supportedGenerationMethods', []):
                print(f"- {m['name']}")
    else:
        print(f"Error ({response.status_code}): {response.text}")
except Exception as e:
    print(f"Failed: {e}")
