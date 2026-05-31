import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=api_key)

models_to_test = ['gemini-2.5-flash', 'gemini-2.0-flash-lite', 'gemini-flash-latest', 'gemini-2.5-flash-lite', 'gemini-pro-latest']

for m in models_to_test:
    print(f"Testing {m}...")
    try:
        model = genai.GenerativeModel(m, system_instruction="You are a helpful assistant.")
        history = [
            {"role": "user", "parts": ["Hi"]},
            {"role": "model", "parts": ["Hello there!"]}
        ]
        chat_session = model.start_chat(history=history)
        response = chat_session.send_message("What is your name?")
        print(f"✅ Success with {m}:", response.text)
        with open("working_model.txt", "w") as f:
            f.write(m)
        break
    except Exception as e:
        print(f"❌ Failed with {m}:", str(e))
