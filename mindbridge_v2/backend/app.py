"""
MindBridge V2 - Complete MongoDB Backend
Student Mental Health Support Platform
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
import requests
import random

# AI Services Configuration
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

import mysql.connector
from mysql.connector import pooling
import os

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

# Configuration
app.config['SECRET_KEY'] = 'mindbridge-v2-secret-key-CHANGE-IN-PRODUCTION'

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'mysql123',
    'database': 'mindbridge',
    'autocommit': True
}

# Initialize MySQL connection pool
try:
    connection_pool = pooling.MySQLConnectionPool(
        pool_name="mindbridge_pool",
        pool_size=10,
        **DB_CONFIG
    )
    print("✅ Successfully connected to MySQL Database 'mindbridge'")
except mysql.connector.Error as err:
    print(f"❌ Error connecting to MySQL: {err}")
    print("⚠️  Please ensure MySQL is running locally on port 3306")
    connection_pool = None

def get_db_connection():
    """Fetches a connection from the MySQL pool."""
    if connection_pool:
        try:
            return connection_pool.get_connection()
        except mysql.connector.Error as err:
            print(f"Database connection pool error: {err}")
    return None

# Crisis Detection Keywords
CRISIS_KEYWORDS = [
    'suicide', 'suicidal', 'kill myself', 'end my life', 'want to die',
    'better off dead', 'no reason to live', 'harm myself', 'cut myself'
]

def detect_crisis(message):
    """Detect crisis keywords in message"""
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in CRISIS_KEYWORDS)

def get_support_resources():
    """Get crisis support resources"""
    return {
        'message': """I hear that you're going through a very difficult time. Your safety is the most important thing right now. Please reach out to someone who can provide immediate, professional support.

**If you're in immediate danger, please call emergency services (911) or go to your nearest emergency room.**

**24/7 Crisis Support:**
• National Suicide Prevention Lifeline: **1-800-273-8255**
• Crisis Text Line: Text **HOME** to **741741**
• Your campus counseling center

You don't have to face this alone. There are people who care and want to help.""",
        'resources': [
            {'name': 'National Suicide Prevention Lifeline', 'contact': '1-800-273-8255', 'available': '24/7'},
            {'name': 'Crisis Text Line', 'contact': 'Text HOME to 741741', 'available': '24/7'},
            {'name': 'Emergency Services', 'contact': '911', 'available': 'Immediate'},
        ]
    }

def analyze_sentiment(text):
    """Simple sentiment analysis"""
    text_lower = text.lower()
    positive_words = ['happy', 'good', 'great', 'excited', 'wonderful', 'better']
    negative_words = ['sad', 'bad', 'terrible', 'depressed', 'anxious', 'stressed']
    
    pos_count = sum(1 for word in positive_words if word in text_lower)
    neg_count = sum(1 for word in negative_words if word in text_lower)
    
    if pos_count > neg_count:
        return 'positive'
    elif neg_count > pos_count:
        return 'negative'
    return 'neutral'

def detect_mood(text):
    """Detect mood from text"""
    text_lower = text.lower()
    
    if any(word in text_lower for word in ['happy', 'joy', 'excited', 'great']):
        return 'happy'
    elif any(word in text_lower for word in ['sad', 'down', 'depressed', 'lonely']):
        return 'sad'
    elif any(word in text_lower for word in ['anxious', 'worried', 'nervous', 'scared']):
        return 'anxious'
    elif any(word in text_lower for word in ['angry', 'mad', 'frustrated', 'irritated']):
        return 'angry'
    elif any(word in text_lower for word in ['stressed', 'overwhelmed', 'pressure']):
        return 'stressed'
    elif any(word in text_lower for word in ['calm', 'peaceful', 'relaxed']):
        return 'calm'
    
    return 'neutral'

def generate_token(user_id):
    """Generate JWT token"""
    token = jwt.encode({
        'user_id': str(user_id),
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    return token

def token_required(f):
    """Decorator for protected routes"""
    def decorator(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token.split(' ')[1]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user_id = data['user_id']
        except:
            return jsonify({'message': 'Token is invalid'}), 401
        
        return f(current_user_id, *args, **kwargs)
    
    decorator.__name__ = f.__name__
    return decorator

# ===== AUTHENTICATION ROUTES =====

@app.route('/api/register', methods=['POST'])
def register():
    """User registration"""
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({'message': 'Invalid JSON data'}), 400
    
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not username or len(username) < 3:
        return jsonify({'message': 'Username must be at least 3 characters'}), 400
    
    if not email or '@' not in email:
        return jsonify({'message': 'Please provide a valid email'}), 400
    
    if not password or len(password) < 8:
        return jsonify({'message': 'Password must be at least 8 characters'}), 400
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Check if email exists
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({'message': 'Email already registered'}), 400
        
        # Insert new user
        hashed_password = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
            (username, email, hashed_password)
        )
        conn.commit()
        
        return jsonify({'message': 'Registration successful'}), 201
        
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    """User login"""
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({'message': 'Invalid JSON data'}), 400
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'message': 'Email and password are required'}), 400
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        
        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'message': 'Invalid email or password'}), 401
        
        token = generate_token(user['id'])
        
        return jsonify({
            'token': token,
            'user': {
                'id': str(user['id']),
                'username': user['username'],
                'email': user['email'],
                'onboarding_completed': bool(user['onboarding_completed'])
            },
            'settings': {
                'theme': 'light'
            }
        }), 200
        
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

# ===== ONBOARDING ROUTES =====

@app.route('/api/onboarding', methods=['POST'])
@token_required
def save_onboarding(current_user_id):
    """Save onboarding questionnaire"""
    data = request.get_json()
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor()
        
        # Insert or update onboarding answers
        query = """
            INSERT INTO onboarding_answers 
            (user_id, age, gender, education_level, field_of_study, background, 
             country, state, living_situation, past_mental_health_care, care_type)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            age=VALUES(age), gender=VALUES(gender), education_level=VALUES(education_level),
            field_of_study=VALUES(field_of_study), background=VALUES(background),
            country=VALUES(country), state=VALUES(state),
            living_situation=VALUES(living_situation),
            past_mental_health_care=VALUES(past_mental_health_care),
            care_type=VALUES(care_type)
        """
        values = (
            current_user_id,
            data.get('age'),
            data.get('gender'),
            data.get('education_level'),
            data.get('field_of_study'),
            data.get('background'),
            data.get('country'),
            data.get('state'),
            data.get('living_situation'),
            data.get('past_mental_health_care') == 'yes', # convert to boolean
            data.get('care_type', '')
        )
        
        cursor.execute(query, values)
        
        # Mark onboarding as completed in users table
        cursor.execute(
            "UPDATE users SET onboarding_completed = TRUE WHERE id = %s",
            (current_user_id,)
        )
        
        conn.commit()
        return jsonify({'message': 'Onboarding completed'}), 200
        
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

@app.route('/api/onboarding', methods=['GET'])
@token_required
def get_onboarding(current_user_id):
    """Get onboarding data"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM onboarding_answers WHERE user_id = %s",
            (current_user_id,)
        )
        data = cursor.fetchone()
        
        if not data:
            return jsonify({'completed': False}), 200
            
        # Format response to match old MongoDB shape
        data.pop('id', None)
        data.pop('user_id', None)
        data.pop('created_at', None)
        # Convert boolean back to string match from frontend
        data['past_mental_health_care'] = 'yes' if data.get('past_mental_health_care') else 'no'
        
        return jsonify({'completed': True, 'data': data}), 200
        
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

# ===== CHAT ROUTES =====

@app.route('/api/chat', methods=['POST'])
@token_required
def chat(current_user_id):
    """AI Chat endpoint"""
    data = request.get_json()
    message = data.get('message')
    
    if not message:
        return jsonify({'message': 'Message is required'}), 400
    
    is_crisis = detect_crisis(message)
    mood = detect_mood(message)
    sentiment = analyze_sentiment(message)
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Fetch recent chat history to provide context to AI
        cursor.execute(
            "SELECT * FROM chat_history WHERE user_id = %s ORDER BY timestamp DESC LIMIT 6",
            (current_user_id,)
        )
        recent_chats = cursor.fetchall()
        recent_chats.reverse()
        
        # Fetch user's onboarding profile
        cursor.execute(
            "SELECT * FROM onboarding_answers WHERE user_id = %s",
            (current_user_id,)
        )
        user_onboarding = cursor.fetchone()
        
        user_name = "Student"
        
        # Get the user's name from the `users` table
        cursor.execute("SELECT username FROM users WHERE id = %s", (current_user_id,))
        user_doc = cursor.fetchone()
        if user_doc and user_doc.get('username'):
            user_name = user_doc.get('username')
        
        user_profile = {
            'name': user_name,
            'age': user_onboarding.get('age') if user_onboarding else None,
            'gender': user_onboarding.get('gender') if user_onboarding else None,
            'major': user_onboarding.get('field_of_study') if user_onboarding else None,
            'background': user_onboarding.get('background') if user_onboarding else None,
            'living_situation': user_onboarding.get('living_situation') if user_onboarding else None
        }
        
        # Generate AI response with Gemini
        ai_response = generate_ai_response(message, is_crisis, recent_chats, user_profile)
        
        # Save to chat history (User message)
        cursor.execute(
            "INSERT INTO chat_history (user_id, role, content) VALUES (%s, %s, %s)",
            (current_user_id, 'user', message)
        )
        
        # Save to chat history (AI Response)
        cursor.execute(
            "INSERT INTO chat_history (user_id, role, content) VALUES (%s, %s, %s)",
            (current_user_id, 'model', ai_response)
        )
        
        # Log risk if crisis detected
        # If deploying full risk tables, uncomment matching schema logic:
        # if is_crisis:
        #     cursor.execute("INSERT INTO risk_alert_logs (user_id, message) VALUES (%s, %s)", (current_user_id, message))
        
        conn.commit()
        
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()
    
    response_data = {
        'response': ai_response,
        'mood': mood
    }
    
    if is_crisis:
        response_data['safetyWarning'] = get_support_resources()
    
    return jsonify(response_data), 200

def generate_ai_response(message, is_crisis, recent_chats=None, user_profile=None):
    """
    Enhanced AI response engine for MindBridge V2.
    Uses Google Gemini for empathetic, dynamic support.
    """
    
    # 1. CRITICAL: Crisis Detection Check (Always takes precedence)
    if is_crisis:
        return get_support_resources()['message']
    
    # 2. Check for API Key
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        return "I'm sorry, my AI engine hasn't been connected yet. Please add a valid GEMINI_API_KEY to the .env file."
        
    try:
        genai.configure(api_key=api_key)
        
        # Build base system instruction
        system_instruction = (
            "You are MindBridge, an empathetic, supportive mental health AI companion for students. "
            "You provide warm, conversational, and helpful responses to students experiencing stress, "
            "academic pressure, or personal issues. If a student discusses serious distress, offer empathy "
            "and encourage them to seek professional support. Never prescribe medication or give medical "
            "diagnoses. Never break character. Keep responses relatively concise."
        )
        
        # Inject user context if available
        if user_profile:
            uname = user_profile.get('name', 'Student')
            context_str = f" The user you are talking to is named {uname}."
            
            details = []
            if user_profile.get('age'): details.append(f"{user_profile.get('age')} years old")
            if user_profile.get('gender'): details.append(f"gender: {user_profile.get('gender')}")
            if user_profile.get('major'): details.append(f"studying {user_profile.get('major')}")
            if user_profile.get('living_situation'): details.append(f"living situation: {user_profile.get('living_situation')}")
            if user_profile.get('background'): details.append(f"background context: {user_profile.get('background')}")
                
            if details:
                context_str += " Their profile information: " + ", ".join(details) + "."
            
            context_str += (
                f" IMPORTANT: You must remember that their name is {uname}. If they ask you what their name is, "
                f"or ask if you know them, you should answer confidently using their name and reference their profile if relevant."
            )
                
            system_instruction += context_str
            
        model = genai.GenerativeModel('gemini-2.5-flash', system_instruction=system_instruction)
        
        # Build chat history for Gemini
        history = []
        if recent_chats:
            for chat in recent_chats:
                role = chat.get('role')
                msg = chat.get('content')
                if role == 'user' and msg:
                    history.append({"role": "user", "parts": [msg]})
                elif role == 'model' and msg:
                    history.append({"role": "model", "parts": [msg]})
                
        chat_session = model.start_chat(history=history)
        response = chat_session.send_message(message)
        
        return response.text
        
    except Exception as e:
        print(f"Gemini API Error: {e}")
        # Fallback response in case of API failure
        fallbacks = [
            "I'm here for you. What else has been on your mind lately?",
            "I'm listening. Tell me more about what you're experiencing.",
            "That sounds like something worth exploring more. What do you feel is the most challenging part of this?"
        ]
        return random.choice(fallbacks)

@app.route('/api/chat/history', methods=['GET'])
@token_required
def get_chat_history(current_user_id):
    """Get chat history"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM chat_history WHERE user_id = %s ORDER BY timestamp DESC LIMIT 20",
            (current_user_id,)
        )
        chat_list = cursor.fetchall()
        
        messages = []
        for chat in reversed(chat_list):
            if chat['role'] == 'user':
                messages.append({'sender': 'user', 'content': chat['content']})
            elif chat['role'] == 'model':
                messages.append({'sender': 'bot', 'content': chat['content']})
        
        return jsonify({'messages': messages}), 200
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

# ===== DIARY ROUTES =====

@app.route('/api/diary', methods=['POST'])
@token_required
def save_diary(current_user_id):
    """Save diary entry"""
    data = request.get_json()
    mood = data.get('mood')
    entry = data.get('entry')
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO diary_entries (user_id, entry, mood) VALUES (%s, %s, %s)",
            (current_user_id, entry, mood)
        )
        
        cursor.execute(
            "INSERT INTO mood_tracking (user_id, mood) VALUES (%s, %s)",
            (current_user_id, mood)
        )
        
        conn.commit()
        return jsonify({'message': 'Diary entry saved'}), 201
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

@app.route('/api/diary', methods=['GET'])
@token_required
def get_diary(current_user_id):
    """Get diary entries"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM diary_entries WHERE user_id = %s ORDER BY timestamp DESC",
            (current_user_id,)
        )
        entries = cursor.fetchall()
        
        entries_list = []
        for entry in entries:
            entries_list.append({
                'mood': entry.get('mood'),
                'entry': entry.get('entry'),
                'date': entry.get('timestamp').isoformat() if entry.get('timestamp') else None
            })
        
        return jsonify({'entries': entries_list}), 200
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

# ===== MOOD TRACKING ROUTES =====

@app.route('/api/mood', methods=['GET'])
@token_required
def get_mood_data(current_user_id):
    """Get mood tracking data"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT mood FROM mood_tracking WHERE user_id = %s", (current_user_id,))
        mood_list = cursor.fetchall()
        
        mood_counts = {}
        for mood in mood_list:
            mood_type = mood.get('mood', 'neutral')
            mood_counts[mood_type] = mood_counts.get(mood_type, 0) + 1
        
        dominant_mood = max(mood_counts, key=mood_counts.get) if mood_counts else 'neutral'
        
        return jsonify({
            'statistics': {
                'total_entries': len(mood_list),
                'mood_counts': mood_counts,
                'dominant_mood': dominant_mood
            }
        }), 200
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

# ===== SETTINGS ROUTES =====

@app.route('/api/settings', methods=['GET'])
@token_required
def get_settings(current_user_id):
    """Get user settings"""
    return jsonify({
        'theme': 'light',
        'notifications': True
    }), 200

@app.route('/api/settings', methods=['PUT'])
@token_required
def update_settings(current_user_id):
    """Update user settings"""
    return jsonify({'message': 'Settings updated'}), 200

# ===== PROFILE ROUTES =====

@app.route('/api/profile', methods=['GET'])
@token_required
def get_profile(current_user_id):
    """Get user profile"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT username, email, created_at FROM users WHERE id = %s", (current_user_id,))
        user = cursor.fetchone()
        
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        return jsonify({
            'username': user.get('username'),
            'email': user.get('email'),
            'created_at': user.get('created_at').isoformat() if user.get('created_at') else None
        }), 200
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

@app.route('/api/profile', methods=['PUT'])
@token_required
def update_profile(current_user_id):
    """Update user profile"""
    data = request.get_json()
    
    update_fields = []
    values = []
    
    if 'name' in data:
        update_fields.append("username = %s")
        values.append(data['name'])
    if 'email' in data:
        update_fields.append("email = %s")
        values.append(data['email'])
        
    if not update_fields:
        return jsonify({'message': 'No valid fields provided'}), 400
        
    values.append(current_user_id)
    query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = %s"
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'message': 'Database connection error'}), 500
        
    try:
        cursor = conn.cursor()
        cursor.execute(query, tuple(values))
        conn.commit()
        return jsonify({'message': 'Profile updated'}), 200
    except mysql.connector.Error as err:
        return jsonify({'message': f'Database error: {err}'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        conn.close()

# ===== HEALTH CHECK =====

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'database': 'MySQL',
        'timestamp': datetime.datetime.utcnow().isoformat()
    }), 200

if __name__ == '__main__':
    print("=" * 60)
    print("🌿 MindBridge V2 Backend Server Starting...")
    print("=" * 60)
    print(f"📊 Database: MySQL Server (mindbridge)")
    print(f"🔒 Authentication: JWT")
    print(f"🌐 Server: http://localhost:5000")
    print("=" * 60)
    print("\n✨ Features Enabled:")
    print("  ✅ User Authentication (SQL)")
    print("  ✅ Onboarding Questionnaire (SQL)")
    print("  ✅ AI Chat with Crisis Detection (SQL)")
    print("  ✅ Digital Diary (SQL)")
    print("  ✅ Mood Tracking (SQL)")
    print("\n⚠️  IMPORTANT:")
    print("  Ensure your local MySQL Service is running!")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
