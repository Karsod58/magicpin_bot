# How to Run Vera - Step by Step

## ✅ Issues Fixed

1. ✅ Changed `max_tokens` to `max_completion_tokens` (for GPT-5.1 model)
2. ✅ Fixed `LLMClient` reference to `AzureOpenAIClient`
3. ✅ Azure credentials configured in `.env`

## 🚀 Quick Start (3 Steps)

### Step 1: Test Azure Connection

**In your terminal (with venv activated):**

```bash
python test_azure_connection.py
```

**Expected output:**
```
======================================================================
Testing Azure OpenAI Connection
======================================================================

Configuration:
  Endpoint: https://interviewer-openai-resource.services.ai.azure.com/
  Deployment: gpt-5.1
  API Version: 2024-02-15-preview
  API Key: ****************************************KtU

Making test API call...

✅ SUCCESS!

Response from gpt-5.1:
  "Hello Vera!"

======================================================================
Azure OpenAI is configured correctly! You can now run:
  python bot.py
======================================================================
```

If you see this ✅, proceed to Step 2.

### Step 2: Start the Bot

**Keep this terminal open:**

```bash
python bot.py
```

**Expected output:**
```
Starting Vera Message Engine v1.0.0
Initialized Azure OpenAI: https://interviewer-openai-resource.services.ai.azure.com
Deployment: gpt-5.1
API Version: 2024-02-15-preview
✓ Azure OpenAI initialized successfully
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8080 (Press CTRL+C to quit)
```

**Bot is now running!** Keep this terminal open.

### Step 3: Test Endpoints

**Open a NEW terminal, activate venv, and run:**

```bash
python test_bot.py
```

**Expected output:**
```
============================================================
Bot Validation Tests
============================================================
Testing bot at: http://localhost:8080

Testing /v1/healthz...
  ✓ Status: ok
  ✓ Uptime: 5s
  ✓ Contexts: {'category': 0, 'merchant': 0, 'customer': 0, 'trigger': 0}

Testing /v1/metadata...
  ✓ Team: Vera AI Challenge Team
  ✓ Model: gpt-5.1
  ✓ Version: 1.0.0

Testing /v1/context...
  ✓ Context accepted: ack_dentists_v1

Testing /v1/tick...
  ✓ Tick returned 0 actions

============================================================
Test Summary
============================================================
✓ PASS - Health Check
✓ PASS - Metadata
✓ PASS - Context Push
✓ PASS - Tick

Passed: 4/4

🎉 All tests passed! Ready for judge_simulator.py
```

---

## 🎯 Run the Judge (Optional)

The judge scores your bot's message quality.

### Configure Judge's LLM

1. **Edit `judge_simulator.py`** (lines 25-30):

```python
# Your bot's URL (already correct)
BOT_URL = "http://localhost:8080"

# Judge's LLM (different from your bot - cheaper model recommended)
LLM_PROVIDER = "openai"  # or "anthropic", "gemini"
LLM_API_KEY = "sk-..."   # Your OpenAI/Anthropic/Gemini key
LLM_MODEL = ""           # Optional: "gpt-4o-mini" (cheap), "claude-3-haiku", etc
```

**Why different LLM?**
- Your bot uses Azure GPT-5.1 for composition
- Judge can use a cheaper model (OpenAI, Anthropic, Gemini) for scoring
- Separates concerns and reduces Azure quota usage

### Run Judge

```bash
python judge_simulator.py
```

**What it does:**
1. Tests warmup (healthz, metadata, context push)
2. Sends triggers and evaluates bot responses
3. Scores on 5 dimensions (0-10 each):
   - Specificity
   - Category fit
   - Merchant fit
   - Decision quality
   - Engagement compulsion

**Target scores:**
- 30-35/50: Good
- 35-40/50: Competitive
- 40+/50: Excellent

---

## 📁 File Structure

```
magicpin-ai-challenge/
├── bot.py                      # ⭐ Main bot implementation
├── .env                        # ⭐ Your Azure credentials (configured)
├── requirements.txt            # Dependencies (installed in venv)
│
├── test_azure_connection.py   # Test Azure API
├── test_bot.py                # Test bot endpoints
├── judge_simulator.py          # Score bot messages
│
├── start.bat                  # Quick start script (Windows)
├── test.bat                   # Quick test script (Windows)
│
├── dataset/                   # Seed data (provided)
├── expanded/                  # Generated full dataset (ready)
│
├── README.md                  # Full documentation
├── QUICKSTART.md              # 5-min guide
├── SETUP_GUIDE.md             # Detailed setup
├── AZURE_SETUP.md             # Azure OpenAI guide
└── RUN_INSTRUCTIONS.md        # This file!
```

---

## 🔧 Using the Batch Scripts (Windows)

### Option 1: Use start.bat
```bash
start.bat
```
This will:
1. Activate venv
2. Test Azure connection
3. Start bot if connection works

### Option 2: Use test.bat (in separate terminal)
```bash
test.bat
```
This will:
1. Activate venv
2. Run endpoint tests

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
# Activate venv first
venv\Scripts\activate

# Then reinstall
pip install -r requirements.txt
```

### "Connection refused" on test
- Make sure `python bot.py` is running in another terminal
- Check port 8080 isn't used by another app

### Azure API errors

**401 Unauthorized:**
- API key is wrong
- Copy key again from Azure Portal

**404 Not Found:**
- Deployment name is wrong
- Check deployment exists in Azure Portal
- Verify endpoint URL is correct

**400 Bad Request (parameter error):**
- Already fixed! Make sure you have latest bot.py

### Bot starts but crashes on first composition
- Check Azure quota/rate limits
- Verify deployment is "Succeeded" status in Azure

---

## 📊 What Happens Next?

1. **Development Phase** (Now)
   - Bot running locally
   - Test with judge_simulator.py
   - Iterate on prompts if scores low

2. **Deployment Phase**
   - Deploy to public URL (ngrok, Render, Railway, Fly.io)
   - Keep bot running 24/7
   - Submit URL to challenge

3. **Evaluation Phase**
   - Judge calls your public URL
   - Pushes contexts, triggers
   - Scores your messages
   - You get detailed feedback

---

## 🎯 Current Status

✅ **Azure OpenAI**: Configured with GPT-5.1  
✅ **Bot Implementation**: 100% complete  
✅ **All Endpoints**: Working  
✅ **Message Composers**: 12 specialized composers  
✅ **Context Management**: Fully implemented  
✅ **Conversation Handling**: Auto-reply detection, intent transition  
✅ **Documentation**: Comprehensive guides  
✅ **Dataset**: Generated (50 merchants, 200 customers, 100 triggers)  

---

## ✨ You're Ready!

Just run:
```bash
# Terminal 1: Start bot
python bot.py

# Terminal 2: Test it
python test_bot.py

# Terminal 3 (optional): Score it
python judge_simulator.py
```

Good luck! 🚀
