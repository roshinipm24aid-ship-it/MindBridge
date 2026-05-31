# MindBridge - AI Mental Health Chatbot for Students

A comprehensive web-based mental health support platform designed specifically for students, featuring AI chat support, digital diary, mood tracking, and stress relief tools.

## 🌟 Features

### Core Modules

1. **AI Chat Support**
   - 24/7 empathetic AI companion
   - Natural conversation interface
   - Crisis detection and safety warnings
   - Chat history preservation

2. **Digital Diary**
   - Private journaling space
   - Mood emoji selection
   - Timestamped entries
   - Entry history viewing

3. **Mood Tracking**
   - Emotional pattern analysis
   - Weekly statistics
   - Visual mood trends
   - Dominant mood insights

4. **Stress Relief Tools**
   - Guided breathing exercises
   - 5-4-3-2-1 grounding technique
   - Calming affirmations
   - Interactive exercises

5. **User Authentication**
   - Secure registration/login
   - JWT token-based sessions
   - Anonymous display names
   - Password encryption

6. **Profile Management**
   - Update user information
   - Emergency resource access
   - Account settings

7. **Safety Features**
   - Crisis keyword detection
   - Automatic safety warnings
   - Emergency hotline information
   - Professional help recommendations

## 🛠️ Technology Stack

### Frontend
- **HTML5** - Structure and content
- **CSS3** - Styling with custom variables and animations
- **JavaScript (ES6+)** - Client-side functionality
- **Responsive Design** - Mobile-friendly interface

### Backend
- **Python 3.8+**
- **Flask** - Web framework
- **Flask-CORS** - Cross-origin resource sharing
- **PyJWT** - Token authentication
- **Werkzeug** - Password hashing

### Data Storage
- **JSON File-based Database** (Phase 1)
- Can be upgraded to MySQL/PostgreSQL/MongoDB

## 📦 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Text editor or IDE

### Backend Setup

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run the Flask server:**
```bash
python app.py
```

The backend will start on `http://localhost:5000`

### Frontend Setup

1. **Open the project in a local server:**

**Option 1: Using Python's built-in server:**
```bash
# In the root directory (where index.html is)
python -m http.server 8000
```

**Option 2: Using Node.js http-server:**
```bash
npm install -g http-server
http-server -p 8000
```

**Option 3: Using VS Code Live Server:**
- Install "Live Server" extension
- Right-click on `index.html`
- Select "Open with Live Server"

2. **Access the application:**
Open your browser and navigate to:
- `http://localhost:8000` (or the port you specified)

## 🚀 Usage Guide

### Getting Started

1. **Registration:**
   - Click "Sign Up" on the homepage
   - Enter username, email, and password
   - Click "Create Account"

2. **Login:**
   - Enter your email and password
   - Click "Sign In"
   - You'll be redirected to the dashboard

### Dashboard Navigation

- **AI Chat** - Start conversations with the AI companion
- **My Diary** - Write and view diary entries
- **Mood Tracker** - View your emotional statistics
- **Stress Relief** - Access calming exercises
- **Profile** - Update settings and view emergency resources

### Using the AI Chat

1. Type your message in the chat input
2. Press Enter or click Send
3. Wait for the AI response
4. Continue the conversation naturally

**Note:** The AI will detect crisis keywords and provide appropriate safety resources.

### Writing in Your Diary

1. Select a mood emoji that represents how you're feeling
2. Write your thoughts in the text area
3. Click "Save Entry"
4. View your recent entries below

### Tracking Your Mood

- View statistics on dominant moods
- See the number of days logged
- Read personalized insights

### Using Stress Relief Tools

1. **Breathing Exercise:**
   - Click "Start Exercise"
   - Follow the expanding/contracting circle
   - Breathe in and out with the rhythm

2. **Grounding Technique:**
   - Click "Start Practice"
   - Follow the 5-4-3-2-1 sensory steps

3. **Affirmations:**
   - Click "View Affirmations"
   - Read positive, uplifting messages

## 🔒 Security & Privacy

- **Password Security:** Passwords are hashed using Werkzeug's secure hash
- **JWT Authentication:** Sessions managed with encrypted tokens
- **Data Privacy:** All data stored locally in JSON files (not shared)
- **HTTPS Ready:** Configure SSL certificates for production
- **No Third-Party Tracking:** Your conversations remain private

## 📋 API Endpoints

### Authentication
- `POST /api/register` - Register new user
- `POST /api/login` - User login

### Chat
- `POST /api/chat` - Send message to AI
- `GET /api/chat/history` - Get chat history

### Diary
- `POST /api/diary` - Save diary entry
- `GET /api/diary` - Get all diary entries

### Mood
- `GET /api/mood` - Get mood tracking data

### Profile
- `GET /api/profile` - Get user profile
- `PUT /api/profile` - Update user profile

### Health
- `GET /api/health` - Server health check

## 🔧 Configuration

### Backend Configuration

Edit `backend/app.py` to configure:

```python
# Secret key for JWT (change in production!)
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'

# Database file location
app.config['DATABASE_FILE'] = 'mindbridge_db.json'

# Server configuration
app.run(debug=True, host='0.0.0.0', port=5000)
```

### Frontend Configuration

Edit `js/auth.js` and `js/dashboard.js` to update API URL:

```javascript
const API_URL = 'http://localhost:5000/api';
```

## 🌐 Deployment

### Deploying to Production

1. **Backend Deployment:**
   - Use Heroku, Render, or Railway for Flask app
   - Set environment variables for SECRET_KEY
   - Use PostgreSQL or MongoDB for production database
   - Enable HTTPS

2. **Frontend Deployment:**
   - Deploy to Netlify, Vercel, or GitHub Pages
   - Update API_URL to production backend URL
   - Configure CORS on backend

3. **Security Checklist:**
   - [ ] Change SECRET_KEY to a random secure key
   - [ ] Enable HTTPS on both frontend and backend
   - [ ] Set up proper CORS policies
   - [ ] Implement rate limiting
   - [ ] Add input validation and sanitization
   - [ ] Set up database backups
   - [ ] Configure error logging

## 🔮 Future Enhancements (Phase 2+)

- [ ] Voice chat support
- [ ] Integration with professional AI APIs (OpenAI, etc.)
- [ ] Advanced mood analytics with charts
- [ ] Group support sessions
- [ ] Therapist matching service
- [ ] Mobile app (React Native)
- [ ] Multi-language support
- [ ] Advanced crisis intervention
- [ ] Integration with campus counseling services

## 🆘 Emergency Resources

If you or someone you know is in crisis:

- **National Suicide Prevention Lifeline:** 1-800-273-8255 (24/7)
- **Crisis Text Line:** Text HOME to 741741
- **Emergency Services:** Call 911
- **Campus Counseling:** Contact your school's mental health services

## 📄 License

This project is created for educational and mental health support purposes.

## 🤝 Contributing

Contributions are welcome! This project is designed to help students, and any improvements to make it more effective are appreciated.

## ⚠️ Disclaimer

**IMPORTANT:** MindBridge is a supportive tool designed to complement your mental health journey, but it is NOT a substitute for professional mental health care. If you're experiencing a mental health crisis, please contact emergency services or a mental health professional immediately.

## 📞 Support

For technical support or questions:
- Email: support@mindbridge.com
- Open an issue on the project repository

---

**Remember:** Taking care of your mental health is just as important as your physical health. You're not alone, and it's okay to ask for help. 💙
