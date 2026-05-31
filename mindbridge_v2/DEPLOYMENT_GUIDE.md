# Deployment Guide for MindBridge

This guide covers deploying MindBridge to production environments.

## Table of Contents
1. [Pre-Deployment Checklist](#pre-deployment-checklist)
2. [Backend Deployment](#backend-deployment)
3. [Frontend Deployment](#frontend-deployment)
4. [Database Setup](#database-setup)
5. [Security Configuration](#security-configuration)
6. [Domain & SSL](#domain--ssl)

## Pre-Deployment Checklist

Before deploying, ensure:

- [ ] All features tested locally
- [ ] Environment variables configured
- [ ] SECRET_KEY changed from default
- [ ] Database backup strategy planned
- [ ] API keys secured
- [ ] Error logging configured
- [ ] CORS policies set correctly
- [ ] Privacy policy and terms of service ready

## Backend Deployment

### Option 1: Deploy to Heroku

1. **Install Heroku CLI:**
```bash
# Download from https://devcenter.heroku.com/articles/heroku-cli
```

2. **Create Heroku app:**
```bash
cd backend
heroku create mindbridge-backend
```

3. **Add Procfile:**
Create `Procfile` in backend directory:
```
web: gunicorn app:app
```

4. **Add gunicorn to requirements.txt:**
```bash
echo "gunicorn==21.2.0" >> requirements.txt
```

5. **Set environment variables:**
```bash
heroku config:set SECRET_KEY=your-production-secret-key
heroku config:set OPENAI_API_KEY=your-openai-key
```

6. **Deploy:**
```bash
git init
git add .
git commit -m "Initial deployment"
heroku git:remote -a mindbridge-backend
git push heroku main
```

7. **Verify deployment:**
```bash
heroku logs --tail
heroku open
```

### Option 2: Deploy to Render

1. **Create account at https://render.com**

2. **Create new Web Service:**
   - Connect your GitHub repository
   - Select Python environment
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`

3. **Set environment variables in Render dashboard:**
   - `SECRET_KEY`
   - `OPENAI_API_KEY`
   - `DATABASE_URL` (if using PostgreSQL)

4. **Deploy:**
   - Render will auto-deploy on git push

### Option 3: Deploy to Railway

1. **Create account at https://railway.app**

2. **Create new project:**
   - Select "Deploy from GitHub repo"
   - Choose your repository

3. **Configure:**
   - Railway auto-detects Python
   - Add environment variables in Settings
   - Set start command: `python app.py`

4. **Deploy:**
   - Automatic deployment on git push

## Frontend Deployment

### Option 1: Deploy to Netlify

1. **Create account at https://www.netlify.com**

2. **Deploy via drag-and-drop:**
   - Drag your frontend folder to Netlify
   - Or connect GitHub repository

3. **Configure:**
   - Build command: (none needed for static site)
   - Publish directory: `/`

4. **Update API URL:**
   
Edit `js/auth.js` and `js/dashboard.js`:
```javascript
const API_URL = 'https://your-backend-app.herokuapp.com/api';
```

5. **Enable HTTPS:**
   - Netlify provides free SSL automatically

### Option 2: Deploy to Vercel

1. **Install Vercel CLI:**
```bash
npm install -g vercel
```

2. **Deploy:**
```bash
cd mindbridge  # Root directory
vercel
```

3. **Configure:**
   - Follow CLI prompts
   - Update API_URL in JS files
   - Vercel provides auto HTTPS

### Option 3: GitHub Pages

1. **Create gh-pages branch:**
```bash
git checkout -b gh-pages
git push origin gh-pages
```

2. **Enable in GitHub Settings:**
   - Repository Settings → Pages
   - Source: gh-pages branch

3. **Update API URL:**
```javascript
const API_URL = 'https://your-backend.herokuapp.com/api';
```

4. **Access at:**
```
https://yourusername.github.io/mindbridge/
```

## Database Setup

### Using PostgreSQL (Production)

1. **Install psycopg2:**
```bash
pip install psycopg2-binary
```

2. **Update app.py:**
```python
import psycopg2
import os

DATABASE_URL = os.getenv('DATABASE_URL')

def get_db_connection():
    conn = psycopg2.connect(DATABASE_URL, sslmode='require')
    return conn

# Replace JSON file operations with PostgreSQL queries
```

3. **Create database schema:**
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100),
    email VARCHAR(255) UNIQUE,
    password VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE diary_entries (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    mood VARCHAR(50),
    entry TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE chat_history (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    user_message TEXT,
    ai_response TEXT,
    crisis_detected BOOLEAN,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE mood_data (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    mood VARCHAR(50),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

4. **Provision database:**

**Heroku:**
```bash
heroku addons:create heroku-postgresql:mini
```

**Render:**
- Add PostgreSQL database in dashboard
- Connection string provided automatically

## Security Configuration

### 1. Environment Variables

Create `.env` file (never commit this):
```
SECRET_KEY=your-super-secret-key-min-32-chars
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql://...
FLASK_ENV=production
```

### 2. CORS Configuration

Update `app.py`:
```python
from flask_cors import CORS

# Production CORS
CORS(app, resources={
    r"/api/*": {
        "origins": [
            "https://yourdomain.com",
            "https://www.yourdomain.com"
        ],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})
```

### 3. Rate Limiting

Install Flask-Limiter:
```bash
pip install Flask-Limiter
```

Add to app.py:
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/chat', methods=['POST'])
@limiter.limit("30 per minute")
@token_required
def chat(current_user_id):
    # ... existing code
```

### 4. Input Validation

Add validation to all endpoints:
```python
from flask import abort

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    # Validate inputs
    if not data:
        abort(400, 'No data provided')
    
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    
    if len(username) < 3:
        abort(400, 'Username too short')
    
    if '@' not in email:
        abort(400, 'Invalid email')
    
    if len(password) < 8:
        abort(400, 'Password must be at least 8 characters')
    
    # ... rest of code
```

### 5. Error Logging

Configure logging:
```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('mindbridge.log', 
                                      maxBytes=10240, 
                                      backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s '
        '[in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('MindBridge startup')
```

## Domain & SSL

### 1. Custom Domain

**Netlify:**
- Settings → Domain management
- Add custom domain
- Update DNS records

**Heroku:**
```bash
heroku domains:add www.yourdomain.com
```

**Vercel:**
- Settings → Domains
- Add domain and verify

### 2. SSL Certificate

All mentioned platforms provide free SSL:
- Netlify: Automatic Let's Encrypt
- Heroku: Automatic SSL
- Vercel: Automatic SSL
- Render: Automatic SSL

### 3. DNS Configuration

Point your domain to deployment:

```
A Record: @ → [Platform IP]
CNAME: www → [Platform URL]
```

## Monitoring & Maintenance

### 1. Health Checks

Set up monitoring:
- **UptimeRobot:** Free monitoring service
- **Pingdom:** Website monitoring
- **New Relic:** Application performance

### 2. Database Backups

**Heroku:**
```bash
heroku pg:backups:schedule DATABASE_URL --at '02:00 America/Los_Angeles'
```

**Manual backup:**
```bash
heroku pg:backups:capture
heroku pg:backups:download
```

### 3. Log Monitoring

**View logs:**
```bash
# Heroku
heroku logs --tail

# Render
# View in dashboard

# Railway
# View in dashboard
```

### 4. Analytics

Add Google Analytics to frontend:
```html
<!-- In index.html, dashboard.html, etc. -->
<script async src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'GA_MEASUREMENT_ID');
</script>
```

## Post-Deployment Testing

1. **Functionality Test:**
   - [ ] User registration works
   - [ ] Login works
   - [ ] AI chat responds
   - [ ] Diary saves entries
   - [ ] Mood tracker displays
   - [ ] Stress relief tools work

2. **Security Test:**
   - [ ] HTTPS enabled
   - [ ] API keys not exposed
   - [ ] CORS configured correctly
   - [ ] Rate limiting active

3. **Performance Test:**
   - [ ] Page load under 3 seconds
   - [ ] API response under 1 second
   - [ ] Mobile responsive

## Troubleshooting

**Backend not starting:**
- Check logs for errors
- Verify environment variables set
- Ensure all dependencies installed

**Frontend can't connect to backend:**
- Check CORS configuration
- Verify API_URL is correct
- Check backend is running

**Database errors:**
- Verify connection string
- Check database is provisioned
- Review schema matches code

## Support Resources

- **Heroku Docs:** https://devcenter.heroku.com
- **Netlify Docs:** https://docs.netlify.com
- **Render Docs:** https://render.com/docs
- **Vercel Docs:** https://vercel.com/docs

## Conclusion

After deployment:
1. Monitor logs for first 24 hours
2. Test all features thoroughly
3. Set up error alerts
4. Plan regular maintenance windows
5. Keep dependencies updated

Your MindBridge application is now live and helping students! 🎉
