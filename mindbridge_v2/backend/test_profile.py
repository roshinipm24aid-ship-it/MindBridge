import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=api_key)

user_profile = {
    'name': 'Joshua',
    'age': "20",
    'gender': 'Male',
    'major': 'Computer Science',
    'background': 'Loves programming',
    'living_situation': 'On campus'
}

system_instruction = "You are MindBridge."

if user_profile:
    context_str = f" You are currently talking to {user_profile.get('name', 'a student')}."
    
    details = []
    if user_profile.get('age'): details.append(f"{user_profile.get('age')} years old")
    if user_profile.get('gender'): details.append(f"gender: {user_profile.get('gender')}")
    if user_profile.get('major'): details.append(f"studying {user_profile.get('major')}")
    if user_profile.get('living_situation'): details.append(f"living situation: {user_profile.get('living_situation')}")
    if user_profile.get('background'): details.append(f"background context: {user_profile.get('background')}")
        
    if details:
        context_str += " Their profile information: " + ", ".join(details) + "."
        context_str += " Use this context subtly to personalize your advice and be more relatable, but do not sound like a robot reading their profile back to them."
        
    system_instruction += context_str
    
print("SYSTEM PROMPT:")
print(system_instruction)

try:
    model = genai.GenerativeModel('gemini-2.5-flash', system_instruction=system_instruction)
    chat_session = model.start_chat(history=[])
    response = chat_session.send_message("Hi, do you know anything about me?")
    print("\nSUCCESS:", response.text)
except Exception as e:
    import traceback
    with open('error.txt', 'w') as f:
        f.write(str(e) + '\n')
        traceback.print_exc(file=f)
    print("\nERROR written to error.txt")
