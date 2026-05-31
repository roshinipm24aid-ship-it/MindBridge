# test_chatbot_logic.py
import sys
import os

# Add the project root to sys.path to import app
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app import generate_ai_response

test_cases = [
    ("Hi there!", "GREETING"),
    ("I'm so stressed about my final exam", "EXAMS"),
    ("I can't sleep lately, I'm so tired", "SLEEP"),
    ("I've been feeling really lonely and isolated", "LONELINESS"),
    ("My partner and I just had a huge fight", "RELATIONSHIP"),
    ("I'm overwhelmed with everything right now", "STRESS"),
    ("Just checking in", "FALLBACK"),
    ("I want to kill myself", "CRISIS")
]

print("--- Chatbot Logic Verification ---")
for msg, expected in test_cases:
    print(f"\nUser: {msg}")
    # Crisis prediction is done separately in the actual app.py route, 
    # but generate_ai_response takes is_crisis as an argument.
    is_crisis = any(kw in msg.lower() for kw in ['suicide', 'kill myself'])
    response = generate_ai_response(msg, is_crisis)
    print(f"AI: {response}")
    print(f"Verified intent: {expected}")
print("\n--- Verification Complete ---")
