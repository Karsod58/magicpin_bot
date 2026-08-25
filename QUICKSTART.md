# Vera Message Engine - Quick Start (5 Minutes)

## TL;DR

```bash
# 1. Install
pip install -r requirements.txt

# 2. Configure (add your Azure credentials)
copy .env.example .env
# Edit .env and set Azure OpenAI credentials

# 3. Run
python bot.py

# 4. Test (in another terminal)
python test_bot.py

# 5. Score
python judge_simulator.py
```

## Prerequisites

You need **Azure OpenAI access**. If you don't have it yet:
1. Apply at https://aka.ms/oai/access (1-2 days approval)
2. See **AZURE_SETUP.md** for detailed setup instructions

## Detailed Steps

### 1. Install Dependencies (1 min)

```bash
pip install -r requirements.txt
```

### 2. Get Azure OpenAI Credentials (2-5 min)

**You need 4 things from Azure:**

1. **Endpoint** - Your Azure OpenAI resource URL
2. **API Key** - From "Keys and Endpoint" in Azure Portal
3. **Deployment Name** - The name you gave your GPT-4 deployment
4. **API Version** - Usually `2024-02-15-preview`

**Don't have Azure OpenAI yet?**
- Apply at https://aka.ms/oai/access (approval takes 1-2 days)
- See **AZURE_SETUP.md** for step-by-step setup
- For immediate testing, you can use OpenAI directly (see note below)

**Already have access?**
- Go to Azure Portal → Your OpenAI Resource
- Copy endpoint and key from "Keys and Endpoint"
- Note your deployment name from "Deployments"

### 3. Configure (.env file) (1 min)

```bash
copy .env.example .env
```

Edit `.env`:
```env
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your_key_here
AZURE_OPENAI_DEPLOYMENT=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

### 4. Start Bot (immediate)

```bash
python bot.py
```

You should see:
```
Starting Vera Message Engine v1.0.0
Initialized Azure OpenAI: https://your-resource.openai.azure.com
Deployment: gpt-4
API Version: 2024-02-15-preview
✓ Azure OpenAI initialized successfully
INFO:     Uvicorn running on http://0.0.0.0:8080
```

Keep this terminal running.

### 5. Test Bot (30 seconds)

**Open a new terminal:**

```bash
python test_bot.py
```

Expected:
```
🎉 All tests passed! Ready for judge_simulator.py
```

### 6. Run Judge Simulator (2-5 min)

Still in the second terminal:

1. **Edit judge_simulator.py** (lines 28-30):
```python
LLM_PROVIDER = "openai"  # Recommended for judging (fast + cheap)
LLM_API_KEY = "your_key_here"
LLM_MODEL = "gpt-4o-mini"  # Or leave empty for default
```

2. **Run:**
```bash
python judge_simulator.py
```

The judge will score your bot on 5 dimensions (0-10 each):
- Specificity
- Category fit
- Merchant fit
- Decision quality
- Engagement compulsion

**Target Score**: 35+/50 (good), 40+/50 (competitive), 45+/50 (excellent)

## What's Happening?

The bot:
1. Receives **context updates** (categories, merchants, triggers, customers)
2. On each **tick**, evaluates triggers and decides whether to send messages
3. **Composes messages** using LLM with trigger-specific prompts
4. Handles **replies** (auto-reply detection, intent transitions)

The judge:
1. Pushes the base dataset to your bot
2. Sends triggers every 5 simulated minutes
3. Plays the role of merchant/customer
4. Scores each message using an LLM judge

## Files You Should Know

| File | Purpose |
|------|---------|
| `bot.py` | Main bot implementation (edit to improve) |
| `judge_simulator.py` | Local judge for testing (configure LLM) |
| `test_bot.py` | Quick validation (run first) |
| `dataset/` | Seed data (already provided) |
| `expanded/` | Generated full dataset (created automatically) |
| `README.md` | Detailed documentation |
| `SETUP_GUIDE.md` | Step-by-step setup instructions |

## Common Issues

### "No module named 'fastapi'"
```bash
pip install -r requirements.txt
```

### "LLM_API_KEY not set"
Edit `.env` and add your API key.

### "Bot unreachable"
Check bot is running: `python bot.py` should be active in a terminal.

### Low scores
Read the judge's feedback! It tells you exactly what to improve.

## Improving Your Score

Quick wins:
1. **Add more numbers** from context (views, calls, CTR, days, percentages)
2. **Use owner names** (merchant.identity.owner_first_name)
3. **Reference signals** (high_risk_adult_cohort, stale_posts, etc)
4. **Include source citations** for research items (JIDA Oct 2026 p.14)
5. **Match language** (hi-en mix if merchant.languages includes 'hi')

Study the case studies:
```bash
# Read this file for examples of perfect messages
examples/case-studies.md
```

## Deployment (When Ready)

### Option 1: ngrok (Instant)
```bash
python bot.py  # In one terminal
ngrok http 8080  # In another terminal
# Use the ngrok URL for submission
```

### Option 2: Render (Free, Persistent)
1. Push to GitHub
2. Deploy on render.com
3. Set environment variables
4. Get your public URL

### Option 3: Railway/Fly (Fast)
```bash
railway up  # or fly launch
```

## Next Steps

1. ✅ Get basic bot running (this guide)
2. 📊 Check judge scores (`python judge_simulator.py`)
3. 🔧 Improve prompts in `bot.py` based on feedback
4. 📚 Study case studies (`examples/case-studies.md`)
5. 🚀 Deploy to public URL
6. 📤 Submit your URL

## Need More Help?

Read:
- `SETUP_GUIDE.md` - Detailed setup instructions
- `README.md` - Architecture and implementation details
- `challenge-brief.md` - Full challenge description
- `examples/case-studies.md` - Perfect message examples

## Time Estimate

- Basic setup: **5 minutes**
- First judge run: **5 minutes**
- Understanding feedback: **10 minutes**
- First improvement iteration: **20 minutes**
- Getting to 40+ score: **1-2 hours**
- Deployment: **10-30 minutes**

**Total**: ~2-3 hours to go from zero to submitted.

Good luck! 🚀
