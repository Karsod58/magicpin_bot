#!/usr/bin/env python3
"""
Vera - magicpin AI Merchant Assistant
Message Composition Engine

A stateful HTTP server that receives context updates and composes
engaging merchant/customer messages using LLM-powered composition.
"""

import os
import json
import time
from datetime import datetime
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
import uvicorn
import requests  # For Azure OpenAI API calls

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# =============================================================================
# CONFIGURATION
# =============================================================================

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")  # e.g., https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4")  # Your deployment name
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

# Server Configuration
BOT_PORT = int(os.getenv("BOT_PORT", "8080"))
BOT_HOST = os.getenv("BOT_HOST", "0.0.0.0")

# Team Metadata
TEAM_NAME = os.getenv("TEAM_NAME", "Vera Engine Team")
TEAM_MEMBERS = os.getenv("TEAM_MEMBERS", "AI Builder").split(",")
TEAM_EMAIL = os.getenv("TEAM_EMAIL", "team@example.com")
BOT_VERSION = "1.0.0"

# =============================================================================
# LLM CLIENT - AZURE OPENAI
# =============================================================================

class AzureOpenAIClient:
    """Azure OpenAI client with temperature=0 for determinism."""
    
    def __init__(self, endpoint: str, api_key: str, deployment: str, api_version: str = "2024-02-15-preview"):
        self.endpoint = endpoint.rstrip('/')
        self.api_key = api_key
        self.deployment = deployment
        self.api_version = api_version
        
        # Validate configuration
        if not self.endpoint:
            raise ValueError("AZURE_OPENAI_ENDPOINT is required")
        if not self.api_key:
            raise ValueError("AZURE_OPENAI_API_KEY is required")
        if not self.deployment:
            raise ValueError("AZURE_OPENAI_DEPLOYMENT is required")
        
        print(f"Initialized Azure OpenAI: {self.endpoint}")
        print(f"Deployment: {self.deployment}")
        print(f"API Version: {self.api_version}")
    
    def complete(self, system: str, user: str, max_tokens: int = 2000, temperature: float = 0.0) -> str:
        """
        Call Azure OpenAI with system + user prompt.
        Returns completion text.
        """
        import requests
        
        url = f"{self.endpoint}/openai/deployments/{self.deployment}/chat/completions?api-version={self.api_version}"
        
        headers = {
            "Content-Type": "application/json",
            "api-key": self.api_key
        }
        
        payload = {
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            "temperature": temperature,
            "max_completion_tokens": max_tokens,  # Changed from max_tokens for newer models
            "top_p": 1.0,
            "frequency_penalty": 0,
            "presence_penalty": 0
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data["choices"][0]["message"]["content"]
            
        except requests.exceptions.RequestException as e:
            print(f"Azure OpenAI API Error: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response: {e.response.text}")
            raise RuntimeError(f"Azure OpenAI API call failed: {e}")
        except KeyError as e:
            print(f"Unexpected response format: {e}")
            raise RuntimeError(f"Failed to parse Azure OpenAI response: {e}")
    
    @property
    def model(self) -> str:
        """Return deployment name as model identifier."""
        return self.deployment

# =============================================================================
# CONTEXT STORE
# =============================================================================

@dataclass
class ContextVersion:
    """Stores a versioned context payload."""
    version: int
    payload: Dict[str, Any]
    delivered_at: str

class ContextStore:
    """In-memory context store with version management."""
    
    def __init__(self):
        self.categories: Dict[str, ContextVersion] = {}
        self.merchants: Dict[str, ContextVersion] = {}
        self.customers: Dict[str, ContextVersion] = {}
        self.triggers: Dict[str, ContextVersion] = {}
        self.conversations: Dict[str, List[Dict]] = {}  # conversation_id -> turns
        self.suppressed: set = set()  # suppression_keys to avoid duplicate sends
    
    def push(self, scope: str, context_id: str, version: int, payload: Dict, delivered_at: str) -> tuple[bool, Optional[str], int]:
        """
        Push a context update. Returns (accepted, reason, current_version).
        Idempotent by (context_id, version).
        """
        # Map scope to store attribute name
        scope_map = {
            "category": "categories",
            "merchant": "merchants",
            "customer": "customers",
            "trigger": "triggers"
        }
        
        store_name = scope_map.get(scope)
        if not store_name:
            return False, "invalid_scope", 0
        
        store = getattr(self, store_name)
        
        current = store.get(context_id)
        if current and current.version > version:
            return False, "stale_version", current.version
        
        if current and current.version == version:
            return True, None, version  # Idempotent - no-op
        
        store[context_id] = ContextVersion(version, payload, delivered_at)
        return True, None, version
    
    def get_category(self, slug: str) -> Optional[Dict]:
        ctx = self.categories.get(slug)
        return ctx.payload if ctx else None
    
    def get_merchant(self, merchant_id: str) -> Optional[Dict]:
        ctx = self.merchants.get(merchant_id)
        return ctx.payload if ctx else None
    
    def get_customer(self, customer_id: str) -> Optional[Dict]:
        ctx = self.customers.get(customer_id)
        return ctx.payload if ctx else None
    
    def get_trigger(self, trigger_id: str) -> Optional[Dict]:
        ctx = self.triggers.get(trigger_id)
        return ctx.payload if ctx else None
    
    def is_suppressed(self, suppression_key: str) -> bool:
        return suppression_key in self.suppressed
    
    def suppress(self, suppression_key: str):
        self.suppressed.add(suppression_key)
    
    def add_conversation_turn(self, conv_id: str, turn: Dict):
        if conv_id not in self.conversations:
            self.conversations[conv_id] = []
        self.conversations[conv_id].append(turn)
    
    def get_conversation(self, conv_id: str) -> List[Dict]:
        return self.conversations.get(conv_id, [])
    
    def counts(self) -> Dict[str, int]:
        return {
            "category": len(self.categories),
            "merchant": len(self.merchants),
            "customer": len(self.customers),
            "trigger": len(self.triggers)
        }

# =============================================================================
# MESSAGE COMPOSER
# =============================================================================

class MessageComposer:
    """
    The core composition engine. Takes 4 contexts and produces a message.
    Uses LLM with carefully crafted prompts per trigger kind.
    """
    
    def __init__(self, llm: AzureOpenAIClient):
        self.llm = llm
    
    def compose(
        self,
        category: Dict,
        merchant: Dict,
        trigger: Dict,
        customer: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Main composition function.
        Returns: {body, cta, send_as, suppression_key, rationale}
        """
        trigger_kind = trigger.get("kind", "generic")
        
        # Dispatch to specialized composer based on trigger kind
        if trigger_kind in ["research_digest", "regulation_change"]:
            return self._compose_research_compliance(category, merchant, trigger, customer)
        elif trigger_kind in ["recall_due", "appointment_tomorrow"]:
            return self._compose_recall_reminder(category, merchant, trigger, customer)
        elif trigger_kind in ["perf_dip", "perf_spike"]:
            return self._compose_performance_alert(category, merchant, trigger, customer)
        elif trigger_kind in ["renewal_due"]:
            return self._compose_renewal(category, merchant, trigger, customer)
        elif trigger_kind in ["curious_ask_due"]:
            return self._compose_curious_ask(category, merchant, trigger, customer)
        elif trigger_kind in ["ipl_match_today", "festival_upcoming"]:
            return self._compose_event_based(category, merchant, trigger, customer)
        elif trigger_kind in ["customer_lapsed_soft", "customer_lapsed_hard"]:
            return self._compose_customer_winback(category, merchant, trigger, customer)
        elif trigger_kind in ["wedding_package_followup", "bridal_followup"]:
            return self._compose_customer_followup(category, merchant, trigger, customer)
        elif trigger_kind in ["active_planning_intent"]:
            return self._compose_planning_support(category, merchant, trigger, customer)
        elif trigger_kind in ["review_theme_emerged"]:
            return self._compose_review_insight(category, merchant, trigger, customer)
        elif trigger_kind in ["milestone_reached"]:
            return self._compose_milestone(category, merchant, trigger, customer)
        elif trigger_kind in ["seasonal_perf_dip"]:
            return self._compose_seasonal_reframe(category, merchant, trigger, customer)
        else:
            return self._compose_generic(category, merchant, trigger, customer)
    
    def _build_system_prompt(self, category: Dict, trigger_kind: str) -> str:
        """Build the system prompt based on category voice and trigger type."""
        voice = category.get("voice", {})
        tone = voice.get("tone", "professional")
        taboos = voice.get("vocab_taboo", [])
        
        system = f"""You are Vera, magicpin's AI assistant for merchant growth. You help merchants improve their business.

CATEGORY: {category.get('slug', 'unknown')}
VOICE TONE: {tone}
VOCABULARY TABOOS: {', '.join(taboos[:5]) if taboos else 'none'}

CRITICAL RULES:
1. Use REAL data from context - never fabricate numbers, offers, or names
2. Be SPECIFIC - use actual numbers, dates, percentages from the context
3. Keep messages CONCISE - 2-3 sentences max for merchant-facing
4. ONE clear CTA - binary yes/no or simple action
5. Match merchant's language preference (Hindi-English mix if languages include 'hi')
6. NO generic "increase sales" messaging - be specific to THIS merchant's situation
7. Source citations for research/compliance items
8. For customer-facing: warm, respectful, no medical/legal claims

OUTPUT FORMAT:
Respond with ONLY a JSON object (no markdown, no explanation):
{{
  "body": "the WhatsApp message text",
  "cta": "binary_yes_no" or "open_ended" or "none",
  "send_as": "vera" or "merchant_on_behalf",
  "rationale": "1-2 sentence explanation of decision quality"
}}
"""
        return system
    
    def _build_merchant_summary(self, merchant: Dict) -> str:
        """Extract key merchant context for the prompt."""
        identity = merchant.get("identity", {})
        perf = merchant.get("performance", {})
        sub = merchant.get("subscription", {})
        signals = merchant.get("signals", [])
        offers = merchant.get("offers", [])
        active_offers = [o for o in offers if o.get("status") == "active"]
        
        summary = f"""MERCHANT: {identity.get('name', 'Unknown')}
Owner: {identity.get('owner_first_name', 'Unknown')}
Location: {identity.get('locality', '')}, {identity.get('city', '')}
Languages: {', '.join(identity.get('languages', ['en']))}
Verified: {identity.get('verified', False)}

SUBSCRIPTION: {sub.get('status', 'unknown')} ({sub.get('plan', '')}), {sub.get('days_remaining', 0)} days left

PERFORMANCE (30d):
- Views: {perf.get('views', 0)}, Calls: {perf.get('calls', 0)}, CTR: {perf.get('ctr', 0):.3f}
- 7d change: views {perf.get('delta_7d', {}).get('views_pct', 0):+.0%}, calls {perf.get('delta_7d', {}).get('calls_pct', 0):+.0%}

ACTIVE OFFERS: {', '.join([o.get('title', '') for o in active_offers]) if active_offers else 'None'}

SIGNALS: {', '.join(signals) if signals else 'None'}
"""
        return summary
    
    def _build_trigger_summary(self, trigger: Dict) -> str:
        """Extract key trigger context."""
        payload = trigger.get("payload", {})
        return f"""TRIGGER: {trigger.get('kind', 'unknown')}
Urgency: {trigger.get('urgency', 1)}/5
Scope: {trigger.get('scope', 'merchant')}
Source: {trigger.get('source', 'internal')}
Payload: {json.dumps(payload, indent=2)}
"""
    
    def _compose_research_compliance(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose research digest or compliance alert."""
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        # Extract digest item
        digest = category.get("digest", [])
        payload = trigger.get("payload", {})
        top_item_id = payload.get("top_item_id", "")
        digest_item = next((d for d in digest if d.get("id") == top_item_id), None)
        
        peer_stats = category.get("peer_stats", {})
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

CATEGORY CONTEXT:
Peer Stats: avg_rating={peer_stats.get('avg_rating', 0)}, avg_ctr={peer_stats.get('avg_ctr', 0):.3f}

DIGEST ITEM: {json.dumps(digest_item, indent=2) if digest_item else 'Not found'}

TASK: Compose a message about this research/compliance item. Make it:
1. Specific to the merchant's patient/customer cohort (use signals if relevant)
2. Include source citation
3. Offer to help with next step
4. Keep it clinical/peer tone for {category.get('slug')}

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _compose_recall_reminder(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose customer recall reminder."""
        if not customer:
            return self._fallback_response(trigger, "No customer context for recall")
        
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        payload = trigger.get("payload", {})
        slots = payload.get("available_slots", [])
        
        cust_identity = customer.get("identity", {})
        cust_prefs = customer.get("preferences", {})
        offers = merchant.get("offers", [])
        active_offers = [o for o in offers if o.get("status") == "active"]
        
        user_prompt = f"""MERCHANT: {merchant.get('identity', {}).get('name', '')}
Owner: {merchant.get('identity', {}).get('owner_first_name', '')}

CUSTOMER: {cust_identity.get('name', '')}
Language: {cust_identity.get('language_pref', 'english')}
State: {customer.get('state', 'unknown')}
Last visit: {customer.get('relationship', {}).get('last_visit', '')}

TRIGGER: {trigger.get('kind')}
Service due: {payload.get('service_due', '')}
Available slots: {json.dumps(slots)}

ACTIVE OFFERS: {', '.join([o.get('title') for o in active_offers])}

TASK: Compose a customer recall reminder message. Requirements:
1. Warm, personal tone using customer name
2. Match language preference (hi-en mix if specified)
3. Reference specific slots from trigger payload
4. Include active offer if relevant
5. Clear call to action (Reply 1/2 for slot choice)
6. Send as "merchant_on_behalf" (from merchant's number)

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        result = self._parse_llm_response(response, trigger)
        result["send_as"] = "merchant_on_behalf"  # Force for customer messages
        return result
    
    def _compose_performance_alert(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose performance dip/spike message."""
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        payload = trigger.get("payload", {})
        metric = payload.get("metric", "views")
        delta_pct = payload.get("delta_pct", 0)
        
        peer_stats = category.get("peer_stats", {})
        merchant_ctr = merchant.get("performance", {}).get("ctr", 0)
        peer_ctr = peer_stats.get("avg_ctr", 0)
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

PEER BENCHMARK: CTR = {peer_ctr:.3f}
THIS MERCHANT: CTR = {merchant_ctr:.3f} ({'ABOVE' if merchant_ctr > peer_ctr else 'BELOW'} peer)

TASK: Compose a performance alert. Requirements:
1. Lead with the specific number ({metric} {delta_pct:+.0%})
2. Compare to peer benchmark if relevant
3. Offer ONE concrete action (not generic advice)
4. Keep it operator-to-operator tone

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _compose_renewal(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose subscription renewal reminder."""
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        payload = trigger.get("payload", {})
        days = payload.get("days_remaining", 0)
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

TASK: Compose a renewal reminder. Requirements:
1. Lead with specific days remaining ({days} days)
2. Reference their current plan benefits
3. Low-pressure, factual tone
4. Clear renewal CTA

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _compose_curious_ask(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose a curious ask - asking merchant a question."""
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

TASK: Ask the merchant a curious question about their business. Requirements:
1. Ask about what's in demand / what customers are asking for
2. Offer reciprocity - "I'll turn your answer into X"
3. Low-stakes, no commitment required
4. Respect their time (5 min max)

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _compose_event_based(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose event-based message (IPL, festival, etc)."""
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        payload = trigger.get("payload", {})
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

EVENT DETAILS: {json.dumps(payload)}

TASK: Compose an event-based message. Requirements:
1. Reference specific event details (match, venue, time)
2. Add nuanced guidance (not just "run promo")
3. Leverage existing offers if any
4. Time-sensitive, actionable

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _compose_customer_winback(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose customer lapse winback message."""
        if not customer:
            return self._fallback_response(trigger, "No customer context for winback")
        
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        cust_identity = customer.get("identity", {})
        rel = customer.get("relationship", {})
        
        user_prompt = f"""MERCHANT: {merchant.get('identity', {}).get('name', '')}
Owner: {merchant.get('identity', {}).get('owner_first_name', '')}

CUSTOMER: {cust_identity.get('name', '')}
Language: {cust_identity.get('language_pref', 'english')}
Last visit: {rel.get('last_visit', '')}
Visits total: {rel.get('visits_total', 0)}

TRIGGER: {trigger.get('kind')}

TASK: Compose a winback message. Requirements:
1. No-shame framing ("happens to everyone")
2. Reference their past goal/service if known
3. Offer a no-commitment trial or slot
4. Send as "merchant_on_behalf"

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        result = self._parse_llm_response(response, trigger)
        result["send_as"] = "merchant_on_behalf"
        return result
    
    def _compose_customer_followup(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose customer followup (bridal, treatment, etc)."""
        if not customer:
            return self._fallback_response(trigger, "No customer context for followup")
        
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        payload = trigger.get("payload", {})
        cust_identity = customer.get("identity", {})
        
        user_prompt = f"""MERCHANT: {merchant.get('identity', {}).get('name', '')}
Owner: {merchant.get('identity', {}).get('owner_first_name', '')}

CUSTOMER: {cust_identity.get('name', '')}
Wedding date: {payload.get('wedding_date', '')}
Days to wedding: {payload.get('days_to_wedding', 0)}
Next step: {payload.get('next_step_window_open', '')}

TASK: Compose a wedding package followup. Requirements:
1. Reference days to wedding (specific number)
2. Frame current window (e.g. "perfect for skin prep")
3. Include pricing if relevant
4. Offer preferred time slot
5. Send as "merchant_on_behalf"

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        result = self._parse_llm_response(response, trigger)
        result["send_as"] = "merchant_on_behalf"
        return result
    
    def _compose_planning_support(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose planning support when merchant shows active intent."""
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        payload = trigger.get("payload", {})
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

MERCHANT'S INTENT: {payload.get('intent_topic', '')}
LAST MESSAGE: "{payload.get('merchant_last_message', '')}"

TASK: Merchant showed active planning intent. Compose a response that:
1. Delivers a COMPLETE draft artifact (package, pricing tiers, etc)
2. Uses their location/category context
3. Offers to handle next step (e.g. draft outreach)
4. Don't ask more questions - execute on the plan

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _compose_review_insight(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose review theme insight message."""
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        payload = trigger.get("payload", {})
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

REVIEW THEME: {payload.get('theme', '')}
Occurrences: {payload.get('occurrences_30d', 0)} in 30 days
Trend: {payload.get('trend', '')}
Quote: "{payload.get('common_quote', '')}"

TASK: Compose a review insight message. Requirements:
1. Lead with the specific pattern (N mentions in 30 days)
2. Quote verbatim from reviews
3. Offer ONE actionable fix (not generic advice)

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _compose_milestone(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose milestone celebration message."""
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        payload = trigger.get("payload", {})
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

MILESTONE: {payload.get('metric', '')} = {payload.get('value_now', 0)} (approaching {payload.get('milestone_value', 0)})

TASK: Compose a milestone message. Requirements:
1. Lead with the specific number
2. Keep it brief and celebratory
3. Offer to leverage it (e.g. share milestone post)

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _compose_seasonal_reframe(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Compose seasonal dip reframe (anxiety reduction)."""
        system = self._build_system_prompt(category, trigger.get("kind"))
        
        payload = trigger.get("payload", {})
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

SEASONAL NOTE: {payload.get('season_note', '')}
Expected: {payload.get('is_expected_seasonal', False)}

TASK: Compose a seasonal reframe message. Requirements:
1. PRE-EMPT anxiety - tell them the dip is normal
2. Give peer range (e.g. "every gym sees -25 to -35%")
3. Reframe as opportunity (save ad spend, focus retention)
4. Offer specific retention action

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _compose_generic(self, category: Dict, merchant: Dict, trigger: Dict, customer: Optional[Dict]) -> Dict:
        """Generic composer for unknown trigger kinds."""
        system = self._build_system_prompt(category, trigger.get("kind", "generic"))
        
        user_prompt = f"""{self._build_merchant_summary(merchant)}

{self._build_trigger_summary(trigger)}

TASK: Compose a message for this trigger. Be specific, useful, and grounded in the context.

Respond with JSON only."""

        response = self.llm.complete(system, user_prompt)
        return self._parse_llm_response(response, trigger)
    
    def _parse_llm_response(self, response: str, trigger: Dict) -> Dict:
        """Parse LLM JSON response. Fallback on errors."""
        try:
            # Try to extract JSON from response
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                json_str = response[start:end]
                result = json.loads(json_str)
                
                # Ensure required fields
                result.setdefault("body", "")
                result.setdefault("cta", "none")
                result.setdefault("send_as", "vera")
                result.setdefault("rationale", "Composed from context")
                
                return result
            else:
                return self._fallback_response(trigger, "No JSON in response")
        except Exception as e:
            return self._fallback_response(trigger, f"Parse error: {e}")
    
    def _fallback_response(self, trigger: Dict, reason: str) -> Dict:
        """Fallback response when composition fails."""
        return {
            "body": f"Quick check - {trigger.get('kind', 'update')} alert. Want details?",
            "cta": "binary_yes_no",
            "send_as": "vera",
            "rationale": f"Fallback due to: {reason}"
        }

from contextlib import asynccontextmanager

# =============================================================================
# FASTAPI APP
# =============================================================================

# Global state
START_TIME = time.time()
context_store = ContextStore()
llm_client: Optional[AzureOpenAIClient] = None
composer: Optional[MessageComposer] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup."""
    global llm_client, composer
    try:
        llm_client = AzureOpenAIClient(
            endpoint=AZURE_OPENAI_ENDPOINT,
            api_key=AZURE_OPENAI_API_KEY,
            deployment=AZURE_OPENAI_DEPLOYMENT,
            api_version=AZURE_OPENAI_API_VERSION
        )
        composer = MessageComposer(llm_client)
        print(f"✓ Azure OpenAI initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize Azure OpenAI: {e}")
        print(f"  Bot will fail to compose messages. Check your environment variables.")
    
    yield
    
    # Cleanup (if needed)
    print("Shutting down...")

app = FastAPI(title="Vera Message Engine", version=BOT_VERSION, lifespan=lifespan)

# =============================================================================
# API MODELS
# =============================================================================

class ContextPushRequest(BaseModel):
    scope: str
    context_id: str
    version: int
    payload: Dict[str, Any]
    delivered_at: str

class TickRequest(BaseModel):
    now: str
    available_triggers: List[str] = []

class ReplyRequest(BaseModel):
    conversation_id: str
    merchant_id: Optional[str] = None
    customer_id: Optional[str] = None
    from_role: str
    message: str
    received_at: str
    turn_number: int

# =============================================================================
# ENDPOINTS
# =============================================================================

@app.get("/v1/healthz")
async def healthz():
    """Health check endpoint."""
    return {
        "status": "ok",
        "uptime_seconds": int(time.time() - START_TIME),
        "contexts_loaded": context_store.counts()
    }

@app.get("/v1/metadata")
async def metadata():
    """Bot identity endpoint."""
    return {
        "team_name": TEAM_NAME,
        "team_members": TEAM_MEMBERS,
        "model": llm_client.model if llm_client else "not_initialized",
        "approach": "Multi-prompt composer with trigger-kind dispatch + LLM composition",
        "contact_email": TEAM_EMAIL,
        "version": BOT_VERSION,
        "submitted_at": datetime.utcnow().isoformat() + "Z"
    }

@app.post("/v1/context")
async def push_context(req: ContextPushRequest):
    """Receive context updates. Idempotent by (context_id, version)."""
    accepted, reason, current_version = context_store.push(
        req.scope, req.context_id, req.version, req.payload, req.delivered_at
    )
    
    if not accepted:
        if reason == "stale_version":
            return {"accepted": False, "reason": reason, "current_version": current_version}
        else:
            raise HTTPException(status_code=400, detail={"accepted": False, "reason": reason})
    
    return {
        "accepted": True,
        "ack_id": f"ack_{req.context_id}_v{req.version}",
        "stored_at": datetime.utcnow().isoformat() + "Z"
    }

@app.post("/v1/tick")
async def tick(req: TickRequest):
    """Periodic tick - bot decides whether to send messages."""
    if not composer:
        return {"actions": []}  # No LLM configured, stay silent
    
    actions = []
    
    for trigger_id in req.available_triggers[:10]:  # Process up to 10 triggers per tick
        trigger = context_store.get_trigger(trigger_id)
        if not trigger:
            continue
        
        # Check suppression
        suppression_key = trigger.get("suppression_key", "")
        if suppression_key and context_store.is_suppressed(suppression_key):
            continue
        
        merchant_id = trigger.get("merchant_id")
        if not merchant_id:
            continue
        
        merchant = context_store.get_merchant(merchant_id)
        if not merchant:
            continue
        
        category_slug = merchant.get("category_slug")
        category = context_store.get_category(category_slug)
        if not category:
            continue
        
        # Get customer if this is a customer-scoped trigger
        customer = None
        customer_id = trigger.get("customer_id")
        if customer_id:
            customer = context_store.get_customer(customer_id)
        
        try:
            # Compose message
            composed = composer.compose(category, merchant, trigger, customer)
            
            # Build action
            conv_id = f"conv_{merchant_id}_{trigger_id.replace('trg_', '')}"
            
            action = {
                "conversation_id": conv_id,
                "merchant_id": merchant_id,
                "customer_id": customer_id,
                "send_as": composed.get("send_as", "vera"),
                "trigger_id": trigger_id,
                "template_name": f"vera_{trigger.get('kind', 'generic')}_v1",
                "template_params": [
                    merchant.get("identity", {}).get("owner_first_name", ""),
                    composed.get("body", "")[:100],
                    "..."
                ],
                "body": composed.get("body", ""),
                "cta": composed.get("cta", "none"),
                "suppression_key": suppression_key,
                "rationale": composed.get("rationale", "")
            }
            
            actions.append(action)
            
            # Suppress to avoid resending
            if suppression_key:
                context_store.suppress(suppression_key)
            
            # Log conversation start
            context_store.add_conversation_turn(conv_id, {
                "from": "vera",
                "body": composed.get("body"),
                "ts": req.now
            })
            
        except Exception as e:
            print(f"Composition error for {trigger_id}: {e}")
            continue
    
    return {"actions": actions[:20]}  # Cap at 20 actions per tick

@app.post("/v1/reply")
async def reply(req: ReplyRequest):
    """Handle merchant/customer reply to a message."""
    if not composer:
        return {"action": "end", "rationale": "No LLM configured"}
    
    # Get conversation history
    conv_history = context_store.get_conversation(req.conversation_id)
    
    # Log this turn
    context_store.add_conversation_turn(req.conversation_id, {
        "from": req.from_role,
        "body": req.message,
        "ts": req.received_at
    })
    
    # Detect auto-reply
    if _is_auto_reply(req.message, conv_history):
        if len([t for t in conv_history if t.get("from") == "merchant"]) >= 2:
            return {
                "action": "end",
                "rationale": "Detected auto-reply pattern (3+ identical). Merchant not at phone."
            }
        else:
            return {
                "action": "wait",
                "wait_seconds": 14400,  # 4 hours
                "rationale": "Detected auto-reply. Waiting for owner to see message."
            }
    
    # Detect hard no / unsubscribe
    if _is_hard_no(req.message):
        return {
            "action": "end",
            "rationale": "Merchant explicitly opted out."
        }
    
    # Detect commitment / intent to proceed
    if _is_commitment(req.message):
        # Switch to action mode - deliver result
        merchant = context_store.get_merchant(req.merchant_id)
        if merchant:
            owner = merchant.get("identity", {}).get("owner_first_name", "")
            return {
                "action": "send",
                "body": f"Great, {owner}! Drafting now — will send in 2 min. You'll get a preview before it goes live.",
                "cta": "none",
                "rationale": "Merchant committed. Switching from qualify to execute mode."
            }
    
    # Default: acknowledge and continue conversation
    return {
        "action": "send",
        "body": "Got it. Let me pull that detail and send it your way.",
        "cta": "none",
        "rationale": "Continuing conversation flow."
    }

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def _is_auto_reply(message: str, history: List[Dict]) -> bool:
    """Detect if message is a canned auto-reply."""
    auto_keywords = ["thank you for contacting", "will respond shortly", "our team will", "automated"]
    message_lower = message.lower()
    
    if any(kw in message_lower for kw in auto_keywords):
        return True
    
    # Check if same message appears multiple times in history
    merchant_messages = [t["body"] for t in history if t.get("from") == "merchant"]
    if message in merchant_messages:
        return True
    
    return False

def _is_hard_no(message: str) -> bool:
    """Detect explicit opt-out."""
    no_keywords = ["not interested", "stop messaging", "don't message", "unsubscribe", "leave me alone"]
    return any(kw in message.lower() for kw in no_keywords)

def _is_commitment(message: str) -> bool:
    """Detect commitment / intent to proceed."""
    commit_keywords = ["yes", "ok", "go ahead", "let's do it", "proceed", "sure", "sounds good"]
    return any(kw in message.lower() for kw in commit_keywords)

# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print(f"Starting Vera Message Engine v{BOT_VERSION}")
    print(f"Azure OpenAI: {AZURE_OPENAI_ENDPOINT}")
    print(f"Deployment: {AZURE_OPENAI_DEPLOYMENT}")
    print(f"Listening on {BOT_HOST}:{BOT_PORT}")
    uvicorn.run(app, host=BOT_HOST, port=BOT_PORT)
