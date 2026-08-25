# Vera Message Engine - Complete Setup Guide

This guide walks you through setting up and testing the Vera message engine from scratch.

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- An API key for one of: Anthropic Claude, OpenAI, or Google Gemini

## Step-by-Step Setup

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI (web framework)
- Uvicorn (ASGI server)
- Anthropic/OpenAI/Gemini SDK (LLM providers)
- Pydantic (data validation)

### Step 2: Configure Environment

1. Copy the example environment file:
```bash
copy .env.example .env
```

2. Edit `.env` with your settings:

```env
# Required: Choose your LLM provider
LLM_PROVIDER=anthropic  # Options: anthropic, openai, gemini

# Required: Your API key
LLM_API_KEY=sk-ant-...  # Get from https://console.anthropic.com
# OR
LLM_API_KEY=sk-...      # Get from https://platform.openai.com
# OR
LLM_API_KEY=...         # Get from https://aistudio.google.com

# Optional: Specify model (defaults provided)
LLM_MODEL=claude-3-5-sonnet-20241022  # Or gpt-4o-mini, gemini-1.5-flash

# Optional: Server config
BOT_PORT=8080
BOT_HOST=0.0.0.0
```

**Getting API Keys:**

- **Anthropic Claude**: https://console.anthropic.com/account/keys (Recommended - best quality)
- **OpenAI GPT**: https://platform.openai.com/api-keys (Fast, widely available)
- **Google Gemini**: https://aistudio.google.com/app/apikey (Has free tier)

### Step 3: Generate Dataset

The challenge provides seed data that needs to be expanded:

```bash
python dataset/generate_dataset.py --seed-dir dataset --out expanded
```

This creates:
- `expanded/categories/` - 5 business categories
- `expanded/merchants/` - 50 merchant profiles
- `expanded/customers/` - 200 customer profiles
- `expanded/triggers/` - 100 event triggers
- `expanded/test_pairs.json` - 30 canonical test cases

**Note:** Dataset generation is deterministic (same seed = same output), so all participants get identical data.

### Step 4: Start the Bot

**Option A: Using the run script (Windows)**
```bash
run.bat
```

**Option B: Direct Python**
```bash
python bot.py
```

You should see:
```
Starting Vera Message Engine v1.0.0
LLM Provider: anthropic
Listening on 0.0.0.0:8080
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8080
```

### Step 5: Verify Bot is Running

Open a new terminal and run the validation tests:

```bash
python test_bot.py
```

Expected output:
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
  ✓ Team: Vera Engine Team
  ✓ Model: claude-3-5-sonnet-20241022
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

### Step 6: Run the Judge Simulator

The judge simulator scores your bot against the official rubric.

1. **Configure the judge's LLM** - Edit `judge_simulator.py` lines 25-45:

```python
# Your bot's URL
BOT_URL = "http://localhost:8080"

# Judge's LLM (can be different from your bot's LLM)
LLM_PROVIDER = "openai"  # Recommended: cheap and fast for judging
LLM_API_KEY = "sk-..."   # Your API key
LLM_MODEL = "gpt-4o-mini"  # Fast and cheap for scoring
```

2. **Run the simulator:**

```bash
python judge_simulator.py
```

The simulator will:
- Test warmup sequence (healthz, metadata, context push)
- Send triggers and evaluate bot's composed messages
- Test auto-reply detection
- Test intent transition handling
- Test hostile message handling
- Score outputs on all 5 dimensions

**Sample Output:**
```
============================================================
                      LLM JUDGE — ALL
============================================================
Bot: http://localhost:8080
LLM: OpenAI (gpt-4o-mini)
Loaded: 5 categories, 50 merchants, 100 triggers

--- WARMUP ---
[PASS] healthz (45ms)
[PASS] metadata — Team: Vera Engine Team, Model: claude-3-5-sonnet-20241022

--- CONTEXT PUSH ---
  [PASS] category/dentists
  [PASS] merchant/drmeera
  ...

--- TICK TEST ---
[INFO] Bot returned 1 action(s) (2340ms)

[LLM] Analyzing message...
  Specificity          [████████████████░░░░] 8/10
    Uses real numbers: 2,100-patient trial, 38% better, page 14
  Category fit         [█████████████████░░░] 9/10
    Clinical vocabulary, peer tone, source citation - excellent
  Merchant fit         [████████████████░░░░] 8/10
    References high-risk-adult cohort from signals
  Decision quality     [███████████████░░░░░] 8/10
    Strong trigger-context integration
  Engagement compulsion [███████████████░░░░░] 7/10
    Curiosity + reciprocity levers, could be sharper on CTA

  Hint: Consider adding social proof (peer adoption) to strengthen compulsion

TOTAL: 40/50
```

### Step 7: Iterate and Improve

Based on judge feedback:

1. **Review score breakdowns** - Judge explains why each score was given
2. **Check hints** - Each message gets a cryptic improvement hint
3. **Adjust prompts** in `bot.py` - Tune the `_compose_*` functions
4. **Re-run judge** - Test improvements

Common improvements:
- Add more specific numbers from context
- Strengthen category voice matching
- Use more merchant-specific signals
- Improve CTA clarity

### Step 8: Deploy for Submission

Once you're happy with local scores, deploy to a public URL.

#### Option A: ngrok (Fastest for Testing)

```bash
# Start bot locally
python bot.py

# In another terminal
ngrok http 8080
```

Copy the ngrok URL (e.g., `https://abc123.ngrok.io`) for submission.

**Pros:** Instant, no setup
**Cons:** URL changes each restart, free tier has limits

#### Option B: Render (Free Tier)

1. Push code to GitHub
2. Go to https://render.com/
3. Create new "Web Service"
4. Connect your GitHub repo
5. Set environment variables (LLM_PROVIDER, LLM_API_KEY)
6. Deploy

**Pros:** Persistent URL, auto-deploys on git push
**Cons:** 10-15 min cold start after inactivity

#### Option C: Railway

```bash
railway login
railway init
railway up
```

**Pros:** Fast, good free tier
**Cons:** Requires Railway CLI

#### Option D: Fly.io

```bash
fly launch
fly deploy
```

**Pros:** Edge deployment, fast
**Cons:** Credit card required

## Troubleshooting

### "Module not found" errors

```bash
pip install -r requirements.txt --upgrade
```

### Bot returns empty actions

Check:
1. Is LLM_API_KEY set correctly?
2. Does the LLM provider match the key?
3. Are contexts actually loaded? (check /v1/healthz)

### Judge says "Bot unreachable"

Check:
1. Is bot running? (should see uvicorn logs)
2. Is BOT_URL correct in judge_simulator.py?
3. Try `curl http://localhost:8080/v1/healthz`

### LLM timeouts

If compositions take >30s:
1. Try a faster model (gpt-4o-mini, gemini-1.5-flash)
2. Check your internet connection
3. Check LLM provider status page

### Context not being used

The bot logs should show:
```
Composition error for trg_001: ...
```

If you see errors, the LLM might be returning invalid JSON. Check bot logs for parse errors.

### Judge scores are low

Common issues:
- **Low Specificity**: Add more numbers from context
- **Low Category Fit**: Check voice/tone in prompts
- **Low Merchant Fit**: Use owner names, signals, actual offers
- **Low Trigger Relevance**: Explicitly reference trigger payload
- **Low Engagement**: Add compulsion levers (loss, curiosity, social proof)

## Testing Checklist

Before submission:

- [ ] `test_bot.py` passes all tests
- [ ] `judge_simulator.py` runs without errors
- [ ] Bot responds within 30s per request
- [ ] Scores >= 35/50 on judge (40+ is competitive)
- [ ] /v1/healthz shows all contexts loaded
- [ ] Messages contain real numbers from context
- [ ] No fabricated data (fake offers, fake competitors)
- [ ] Language preference honored (hi-en mix)
- [ ] Auto-reply detection working
- [ ] Intent transition working
- [ ] Public URL accessible (for deployment)

## Performance Benchmarks

Expected timings:
- `/v1/healthz`: <50ms
- `/v1/metadata`: <50ms
- `/v1/context`: <100ms (per context)
- `/v1/tick`: 2-5s (depends on LLM, number of triggers)
- `/v1/reply`: 2-5s (depends on LLM)

If you're significantly slower:
- Try faster model (gpt-4o-mini ~1-2s, claude-sonnet ~2-3s)
- Check network latency to LLM API
- Profile with `time python test_bot.py`

## Next Steps

1. **Optimize prompts**: Study case studies in `examples/case-studies.md`
2. **Test edge cases**: Push weird triggers, empty contexts, long histories
3. **Monitor logs**: Watch for parse errors, timeouts, fallbacks
4. **Benchmark**: Run judge multiple times, track score distribution
5. **Deploy**: Get public URL, keep bot alive during eval window

## Support

If stuck:
1. Check bot logs (stdout from `python bot.py`)
2. Check judge logs (output from `judge_simulator.py`)
3. Review the briefs (`challenge-brief.md`, `challenge-testing-brief.md`)
4. Check examples (`examples/api-call-examples.md`, `examples/case-studies.md`)

## License

Challenge submission code - modify as needed for your team.
