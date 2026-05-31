# AI Integration Guide for MindBridge

This guide explains how to integrate external AI services (OpenAI, Wonderchat, etc.) with MindBridge.

## Current Setup (Phase 1)

The current implementation uses rule-based responses in `backend/app.py`. The `generate_ai_response()` function provides simple empathetic responses based on keyword matching.

## Integrating OpenAI API

### Step 1: Install OpenAI Package

```bash
pip install openai
```

Add to `requirements.txt`:
```
openai==1.3.0
```

### Step 2: Get API Key

1. Sign up at https://platform.openai.com/
2. Create an API key
3. Store it securely (use environment variables)

### Step 3: Update Backend Code

Replace the `generate_ai_response()` function in `backend/app.py`:

```python
import openai
import os

# At the top of app.py
openai.api_key = os.getenv('OPENAI_API_KEY')

def generate_ai_response(message, is_crisis):
    """
    Generate AI response using OpenAI API
    """
    if is_crisis:
        # Return immediate crisis response
        return """I hear that you're going through an incredibly difficult time...
        [crisis response text]"""
    
    try:
        # Create system prompt for mental health support
        system_prompt = """You are a compassionate mental health support AI for students. 
        Provide empathetic, supportive responses. Never diagnose or prescribe. 
        Encourage professional help when needed. Keep responses concise and warm."""
        
        # Call OpenAI API
        response = openai.ChatCompletion.create(
            model="gpt-4",  # or "gpt-3.5-turbo" for lower cost
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        ai_message = response.choices[0].message.content
        return ai_message
        
    except Exception as e:
        print(f"OpenAI API Error: {e}")
        # Fallback to rule-based response
        return "I'm here to listen. How can I support you today?"
```

### Step 4: Set Environment Variable

**On Linux/Mac:**
```bash
export OPENAI_API_KEY='your-api-key-here'
```

**On Windows:**
```cmd
set OPENAI_API_KEY=your-api-key-here
```

**Using .env file (recommended):**

Create `.env` file in backend directory:
```
OPENAI_API_KEY=your-api-key-here
SECRET_KEY=your-secret-key
```

Update `app.py`:
```python
from dotenv import load_dotenv
load_dotenv()

openai.api_key = os.getenv('OPENAI_API_KEY')
```

## Integrating Other AI Services

### Anthropic Claude API

```python
import anthropic

client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))

def generate_ai_response(message, is_crisis):
    if is_crisis:
        return [crisis response]
    
    try:
        response = client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=200,
            system="You are a compassionate mental health support AI...",
            messages=[
                {"role": "user", "content": message}
            ]
        )
        
        return response.content[0].text
        
    except Exception as e:
        print(f"Claude API Error: {e}")
        return fallback_response()
```

### Google PaLM API

```python
import google.generativeai as palm

palm.configure(api_key=os.getenv('PALM_API_KEY'))

def generate_ai_response(message, is_crisis):
    if is_crisis:
        return [crisis response]
    
    try:
        response = palm.chat(
            context="You are a mental health support chatbot for students...",
            messages=message
        )
        
        return response.last
        
    except Exception as e:
        print(f"PaLM API Error: {e}")
        return fallback_response()
```

## Enhanced Features with AI

### Conversation Memory

Store conversation history to provide context:

```python
def chat(current_user_id):
    data = request.get_json()
    message = data.get('message')
    
    # Get recent chat history
    db = read_db()
    recent_chats = [
        chat for chat in db['chat_history']
        if chat['user_id'] == current_user_id
    ][-5:]  # Last 5 exchanges
    
    # Build conversation history
    messages = []
    for chat in recent_chats:
        messages.append({"role": "user", "content": chat['user_message']})
        messages.append({"role": "assistant", "content": chat['ai_response']})
    
    # Add current message
    messages.append({"role": "user", "content": message})
    
    # Send to AI with full context
    ai_response = generate_ai_response_with_history(messages, is_crisis)
    
    # ... rest of the code
```

### Sentiment Analysis

Add sentiment detection to enhance mood tracking:

```python
from textblob import TextBlob

def analyze_sentiment(text):
    """Analyze sentiment of user message"""
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    
    if polarity > 0.3:
        return 'positive'
    elif polarity < -0.3:
        return 'negative'
    else:
        return 'neutral'

def chat(current_user_id):
    # ... existing code ...
    
    # Add sentiment to mood data
    sentiment = analyze_sentiment(message)
    mood_entry = {
        'user_id': current_user_id,
        'sentiment': sentiment,
        'timestamp': datetime.datetime.now().isoformat()
    }
    db['mood_data'].append(mood_entry)
```

## Best Practices

1. **API Key Security:**
   - Never commit API keys to version control
   - Use environment variables or secret management
   - Rotate keys regularly

2. **Error Handling:**
   - Always have fallback responses
   - Log errors for debugging
   - Handle rate limits gracefully

3. **Cost Management:**
   - Set usage limits on API dashboards
   - Monitor API usage regularly
   - Cache common responses where appropriate
   - Use cheaper models for simple queries

4. **Response Quality:**
   - Test with various inputs
   - Implement response validation
   - Add content filtering
   - Monitor user feedback

5. **Ethical Considerations:**
   - Always prioritize user safety
   - Never diagnose or prescribe
   - Maintain clear disclaimers
   - Provide crisis resources

## Testing AI Integration

Create a test script:

```python
# test_ai.py
from backend.app import generate_ai_response

test_messages = [
    "I'm feeling really anxious about exams",
    "I've been feeling down lately",
    "I'm so stressed I can't sleep",
    "Thank you for listening"
]

for msg in test_messages:
    print(f"User: {msg}")
    response = generate_ai_response(msg, False)
    print(f"AI: {response}\n")
```

## Monitoring & Analytics

Track AI performance:

```python
def log_ai_interaction(user_id, message, response, response_time):
    """Log AI interactions for quality monitoring"""
    log_entry = {
        'user_id': user_id,
        'message_length': len(message),
        'response_length': len(response),
        'response_time': response_time,
        'timestamp': datetime.datetime.now().isoformat()
    }
    
    # Save to analytics database
    with open('ai_analytics.json', 'a') as f:
        f.write(json.dumps(log_entry) + '\n')
```

## Resources

- **OpenAI Documentation:** https://platform.openai.com/docs
- **Wonderchat Docs:** https://docs.wonderchat.io
- **Anthropic Claude:** https://docs.anthropic.com
- **Google PaLM:** https://ai.google.dev/docs

## Support

For questions about AI integration:
- Check API provider documentation
- Review error logs
- Test with simple queries first
- Contact API provider support if needed
