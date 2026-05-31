# MindBridge - Quick Start Guide

## 🚀 Get Started in 5 Minutes!

### Step 1: Extract the ZIP file
Unzip the `mindbridge.zip` file to your desired location.

### Step 2: Set up the Backend

**Open a terminal/command prompt and navigate to the backend folder:**

```bash
cd mindbridge/backend
```

**Install Python dependencies:**

```bash
pip install -r requirements.txt
```

**Start the Flask server:**

```bash
python app.py
```

You should see:
```
MindBridge Backend Server Starting...
Server running on http://localhost:5000
```

✅ Backend is now running! Keep this terminal open.

### Step 3: Set up the Frontend

**Open a NEW terminal/command prompt in the main project folder:**

```bash
cd mindbridge
```

**Start a local web server (choose one method):**

**Option A - Using Python:**
```bash
python -m http.server 8000
```

**Option B - Using Node.js (if installed):**
```bash
npx http-server -p 8000
```

**Option C - Using VS Code:**
1. Install "Live Server" extension
2. Right-click on `index.html`
3. Select "Open with Live Server"

### Step 4: Access the Application

Open your web browser and go to:
```
http://localhost:8000
```

### Step 5: Create an Account

1. Click "Sign Up" button
2. Enter a username, email, and password
3. Click "Create Account"
4. Login with your credentials

### Step 6: Start Using MindBridge! 🎉

You're all set! Explore the features:
- 💬 **AI Chat** - Talk to your AI companion
- 📔 **Diary** - Write your thoughts
- 😊 **Mood Tracker** - Track your emotions
- 🧘 **Stress Relief** - Use calming tools

## Troubleshooting

**Backend won't start:**
- Make sure Python 3.8+ is installed: `python --version`
- Install dependencies: `pip install -r requirements.txt`

**Frontend won't load:**
- Check if backend is running on port 5000
- Try a different port: `python -m http.server 8080`

**Can't login:**
- Make sure backend is running
- Check browser console for errors (F12)

## Need Help?

- Read the full `README.md` for detailed instructions
- Check `DEPLOYMENT_GUIDE.md` for production deployment
- See `AI_INTEGRATION_GUIDE.md` for AI setup

## Important Notes

⚠️ **This is Phase 1** - Uses rule-based AI responses
- To use real AI (OpenAI, etc.), see `AI_INTEGRATION_GUIDE.md`

⚠️ **Security** - Change the SECRET_KEY in `backend/app.py` for production

⚠️ **Disclaimer** - This tool is for support only, not a substitute for professional mental health care

---

Enjoy using MindBridge! Your mental health matters. 💙
