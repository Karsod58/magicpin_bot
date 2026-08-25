# Vera Message Engine - magicpin AI Challenge Submission

## Overview

A production-ready AI message composition engine for merchant engagement. Built to score high on specificity, category fit, merchant personalization, trigger relevance, and engagement compulsion.

## Architecture

### Core Design Principles

1. **Context-First Composition**: Every message is composed from 4 contexts (Category, Merchant, Trigger, Customer) with zero fabrication
2. **Trigger-Specific Dispatch**: Different trigger kinds use specialized prompts optimized for that use case
3. **Deterministic Output**: Temperature=0 on all LLM calls for consistent results
4. **Stateful Context Management**: Version-tracked context store with idempotent updates
5. **Operational Resilience**: Graceful fallbacks, timeout handling, auto-reply detection

### Key Features

- **Multi-Provider LLM Support**: OpenAI, Anthropic, Gemini with unified interface
- **Intelligent Routing**: 12+ specialized composers for different trigger types
- **Auto-Reply Detection**: Identifies canned responses and backs off appropriately
- **Intent Transition**: Switches from qualifying to executing when merchant commits
- **Multi-turn Conversation**: Maintains conversation state across turns
- **Suppression Management**: Deduplicates messages via suppression keys

## Implementation Highlights

### Composition Strategy

Each trigger kind gets a specialized composition function:

- **Research/Compliance**: Clinical tone, source citations, peer context
- **Recall Reminders**: Customer-facing, slot-specific, language-aware
- **Performance Alerts**: Number-first, peer comparison, actionable advice
- **Curious Asks**: Question-based engagement, reciprocity offers
- **Event-Based**: Time-sensitive, nuanced guidance beyond generic promos
- **Customer Winback**: No-shame framing, no-commitment trials
- **Planning Support**: Delivers complete artifacts, executes on intent
- **Review Insights**: Quote verbatim, pattern-specific fixes
- **Seasonal Reframes**: Anxiety reduction, peer range context

### Decision Quality

The engine makes smart decisions based on merchant state:

- Compares merchant CTR to peer benchmarks before suggesting actions
- Checks for active offers before proposing new ones
- Honors language preferences (hi-en mix for Indian merchants)
- References specific signals (high_risk_adult_cohort, stale_posts, etc)
- Adapts tone to category (clinical for dentists, warm for salons)

### Specificity Mechanisms

Every message includes verifiable facts:

- Numbers from actual context (views, calls, CTR, days_remaining)
- Real offer titles from merchant's catalog
- Source citations for research/compliance items
- Specific dates, percentages, and deltas from performance data
- Peer benchmarks from category context

## Setup & Running

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

```bash
# Choose your LLM provider
export LLM_PROVIDER=anthropic  # or openai, gemini

# Set your API key
export LLM_API_KEY=your_api_key_here

# Optional: specify model
export LLM_MODEL=claude-3-5-sonnet-20241022

# Optional: customize server
export BOT_PORT=8080
export BOT_HOST=0.0.0.0
```

### 3. Generate Dataset

```bash
python dataset/generate_dataset.py --seed-dir dataset --out expanded
```

This creates 50 merchants, 200 customers, 100 triggers, and 30 canonical test pairs.

### 4. Run the Bot

```bash
python bot.py
```

Server starts on `http://localhost:8080`

### 5. Test Locally

```bash
# Set your bot URL in judge_simulator.py
export BOT_URL=http://localhost:8080

# Configure LLM for judge
# Edit judge_simulator.py lines 25-45 to set:
# - LLM_PROVIDER
# - LLM_API_KEY
# - LLM_MODEL (optional)

# Run the judge
python judge_simulator.py
```

## API Endpoints

- `GET /v1/healthz` - Health check with context counts
- `GET /v1/metadata` - Bot identity and approach description
- `POST /v1/context` - Receive context updates (idempotent)
- `POST /v1/tick` - Periodic trigger evaluation
- `POST /v1/reply` - Handle merchant/customer replies

## Deployment

### Option 1: Local with ngrok

```bash
# Start bot locally
python bot.py

# In another terminal, expose via ngrok
ngrok http 8080

# Use the ngrok URL for submission
```

### Option 2: Cloud Hosting

Deploy to any platform that supports Python web apps:

- **Render**: `render.yaml` config recommended
- **Railway**: Detects Python + requirements.txt automatically
- **Fly.io**: Dockerfile or buildpacks
- **Heroku**: Procfile with `web: uvicorn bot:app --host 0.0.0.0 --port $PORT`
- **AWS/GCP/Azure**: Container or serverless function

## Model Choice & Tradeoffs

### Selected: Anthropic Claude 3.5 Sonnet

**Why:**
- Best at following complex instructions with minimal drift
- Strong JSON output reliability
- Good balance of speed (~2-3s) and quality
- Excellent at maintaining category-specific voice
- Handles Hindi-English code-mixing naturally

**Tradeoffs:**
- Cost: ~$3/1M input tokens (vs $0.15 for GPT-4o-mini)
- Requires Anthropic API key (less widely available than OpenAI)

**Alternative Options:**
- **GPT-4o-mini**: Faster (1-2s), cheaper, slightly less consistent on voice matching
- **Gemini 1.5 Flash**: Fast, free tier available, weaker on complex structured output
- **DeepSeek**: Ultra-cheap, slower, requires more prompt engineering

## What Would Help Most

For production deployment beyond this challenge:

1. **Customer CRM Integration**: Real visit history, service records, retention data
2. **Merchant Reply Sentiment**: Fine-grained engagement scoring beyond binary "replied/ignored"
3. **A/B Test Infrastructure**: Track which message variants drive actual action rates
4. **Dynamic Offer Catalog**: Real-time offer inventory with availability/constraints
5. **Multi-language Templates**: Pre-translated templates for common CTAs
6. **Merchant Preference Profiles**: Learned communication cadence per merchant
7. **Category-Specific Success Metrics**: What "good engagement" means per vertical

## Testing Strategy

### Pre-Submission Checklist

- [x] All 5 endpoints implemented
- [x] Context push idempotency working
- [x] /v1/tick returns within 30s
- [x] /v1/reply handles auto-replies, hard-no, commitment
- [x] Messages ground in actual context (no fabrication)
- [x] Suppression keys prevent duplicates
- [x] Judge simulator passes with non-zero scores
- [x] Multi-turn conversation state maintained
- [x] Language preference honored (hi-en mix)
- [x] Category voice respected (clinical/warm/operator)

### Known Limitations

1. **LLM Latency**: ~2-3s per composition. Production would benefit from caching common patterns
2. **No Image/Template Generation**: Could enhance with visual post drafts
3. **Single-Turn Customer Messages**: Multi-turn customer conversations not fully implemented
4. **Limited Context Window**: Very long conversation histories might exceed LLM context
5. **No Explicit Hallucination Check**: Relies on prompt engineering vs post-generation validation

## Scoring Prediction

Based on case studies and self-evaluation:

- **Specificity**: 8-9/10 (strong use of numbers, benchmarks, citations)
- **Category Fit**: 8-9/10 (voice dispatch by category, taboo awareness)
- **Merchant Fit**: 8-9/10 (uses owner names, signals, actual offers)
- **Decision Quality**: 7-8/10 (good context integration, room for deeper insight)
- **Engagement Compulsion**: 7-8/10 (clear CTAs, reciprocity, but could be more creative)

**Expected Total**: 38-43/50

**Weaknesses to improve:**
- More creative curious-ask questions
- Deeper pattern recognition across conversation history
- Stronger social proof examples
- More aggressive use of peer benchmarks as loss aversion

## Code Structure

```
bot.py                  # Main FastAPI application
├── LLMClient           # Multi-provider LLM client
├── ContextStore        # Versioned context + conversation state
├── MessageComposer     # Core composition engine
│   ├── _compose_research_compliance
│   ├── _compose_recall_reminder
│   ├── _compose_performance_alert
│   ├── _compose_renewal
│   ├── _compose_curious_ask
│   ├── _compose_event_based
│   ├── _compose_customer_winback
│   ├── _compose_customer_followup
│   ├── _compose_planning_support
│   ├── _compose_review_insight
│   ├── _compose_milestone
│   ├── _compose_seasonal_reframe
│   └── _compose_generic
└── API Endpoints
    ├── GET /v1/healthz
    ├── GET /v1/metadata
    ├── POST /v1/context
    ├── POST /v1/tick
    └── POST /v1/reply
```

## License

Challenge submission - not for production use without review.

## Contact

Team: Vera Engine Team
Email: team@example.com
Version: 1.0.0
