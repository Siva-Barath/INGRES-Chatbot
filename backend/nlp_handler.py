"""
NLP Handler - OpenRouter API (OpenAI-compatible)
Used ONLY for intent detection and entity extraction.
All data and insights come strictly from the CSV dataset. Zero hallucination.

Fixes applied:
- API key loaded from .env (not hardcoded)
- Response caching (avoid redundant API calls)
- Timeout + retry handling
- JSON response validation
- Entity validation against dataset
- Graceful fallback on any failure
"""
import requests
import json
import re
import os
import logging
import hashlib
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

logger = logging.getLogger(__name__)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-20b:free")

# ─── Simple in-memory cache (avoids redundant API calls) ─────────────────────
_cache = {}
MAX_CACHE_SIZE = 200

SYSTEM_PROMPT = """You are a query parser for a groundwater information system about Tamil Nadu, India.
Extract ONLY the intent and entities from the user query. Do NOT generate any answers or data.

Return a JSON object with these fields:
- intent: one of "status", "trend", "list", "compare", "help"
- district: district name if mentioned (string or null)
- taluk: taluk name if mentioned (string or null)
- year: year if mentioned like 2022, 2022-23, 2022-2023 (string or null)
- category: one of "over_exploited", "semi_critical", "critical", "safe", "salinity" if list query (string or null)
- districts: array of exactly 2 district names if compare query (array or null)

Intent rules:
- "status", "safe?", "condition", "how is", "tell me about" -> intent: status
- "trend", "change", "over years", "history", "how has" -> intent: trend
- "list", "show all", "which districts", "districts are" -> intent: list
- "compare", "vs", "versus", "difference between" -> intent: compare

Return ONLY valid JSON, no explanation, no markdown.

Examples:
Query: "What is the status of Salem?"
{"intent":"status","district":"Salem","taluk":null,"year":null,"category":null,"districts":null}

Query: "Compare Salem and Coimbatore"
{"intent":"compare","district":null,"taluk":null,"year":null,"category":null,"districts":["Salem","Coimbatore"]}

Query: "List over-exploited districts"
{"intent":"list","district":null,"taluk":null,"year":null,"category":"over_exploited","districts":null}

Query: "Show trend for Namakkal in 2022-23"
{"intent":"trend","district":"Namakkal","taluk":null,"year":"2022-23","category":null,"districts":null}

Query: "List safe districts"
{"intent":"list","district":null,"taluk":null,"year":null,"category":"safe","districts":null}

Query: "How is groundwater in Chennai?"
{"intent":"status","district":"Chennai","taluk":null,"year":null,"category":null,"districts":null}"""

VALID_INTENTS = {"status", "trend", "list", "compare", "help"}
VALID_CATEGORIES = {"over_exploited", "semi_critical", "critical", "safe", "salinity"}


def _cache_key(query):
    return hashlib.md5(query.strip().lower().encode()).hexdigest()


def _validate_parsed(parsed, valid_districts, valid_taluks):
    """Validate and sanitize LLM output against actual dataset."""
    # Validate intent
    if parsed.get('intent') not in VALID_INTENTS:
        parsed['intent'] = 'status'

    # Validate district against dataset
    if parsed.get('district'):
        name = parsed['district'].upper()
        if name not in valid_districts:
            # Try partial match
            match = next((d for d in valid_districts if name in d or d in name), None)
            parsed['district'] = match.title() if match else None

    # Validate taluk against dataset
    if parsed.get('taluk'):
        name = parsed['taluk'].upper()
        if name not in valid_taluks:
            match = next((t for t in valid_taluks if name in t or t in name), None)
            parsed['taluk'] = match.title() if match else None

    # Validate districts array for compare
    if parsed.get('districts'):
        validated = []
        for d in parsed['districts']:
            name = d.upper()
            if name in valid_districts:
                validated.append(d)
            else:
                match = next((vd for vd in valid_districts if name in vd or vd in name), None)
                if match:
                    validated.append(match.title())
        parsed['districts'] = validated if len(validated) == 2 else None

    # Validate category
    if parsed.get('category') and parsed['category'] not in VALID_CATEGORIES:
        parsed['category'] = None

    return parsed


def parse_query_with_gemini(query, valid_districts=None, valid_taluks=None):
    """
    Use OpenRouter LLM ONLY to extract intent and entities.
    - Checks cache first
    - Retries once on failure
    - Validates output against dataset
    - Falls back to rule-based on any failure
    """
    if not OPENROUTER_API_KEY:
        logger.warning("OPENROUTER_API_KEY not set, using fallback")
        return {'success': False, 'source': 'fallback'}

    # Check cache
    key = _cache_key(query)
    if key in _cache:
        logger.info("NLP cache hit")
        return _cache[key]

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5173",
        "X-Title": "INGRES Groundwater Chatbot"
    }
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f'Query: "{query}"\n\nJSON:'}
        ],
        "temperature": 0.1,
        "max_tokens": 150
    }

    # Try with one retry
    for attempt in range(2):
        try:
            response = requests.post(
                OPENROUTER_URL, headers=headers, json=payload,
                timeout=8  # 8 second timeout
            )

            if response.status_code == 429:
                logger.warning(f"OpenRouter rate limit (attempt {attempt+1})")
                break  # Don't retry on rate limit

            if response.status_code != 200:
                logger.warning(f"OpenRouter error {response.status_code} (attempt {attempt+1})")
                if attempt == 0:
                    continue  # Retry once
                break

            data = response.json()

            # Validate response structure
            if not data.get('choices') or not data['choices'][0].get('message'):
                logger.warning("Invalid OpenRouter response structure")
                break

            text = data["choices"][0]["message"]["content"].strip()

            # Strip markdown fences
            text = re.sub(r'^```(?:json)?\s*', '', text)
            text = re.sub(r'\s*```$', '', text)

            # Extract JSON
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if not json_match:
                logger.warning("No JSON found in LLM response")
                break

            try:
                parsed = json.loads(json_match.group())
            except json.JSONDecodeError:
                logger.warning("Invalid JSON from LLM")
                break

            # Validate entities against dataset
            if valid_districts and valid_taluks:
                parsed = _validate_parsed(parsed, valid_districts, valid_taluks)

            result = {
                'success': True,
                'intent': parsed.get('intent', 'status'),
                'district': parsed.get('district'),
                'taluk': parsed.get('taluk'),
                'year': parsed.get('year'),
                'category': parsed.get('category'),
                'districts': parsed.get('districts'),
                'source': 'openrouter-ai'
            }

            # Cache the result
            if len(_cache) >= MAX_CACHE_SIZE:
                # Remove oldest entry
                oldest = next(iter(_cache))
                del _cache[oldest]
            _cache[key] = result

            logger.info(f"NLP parsed via OpenRouter: intent={result['intent']}")
            return result

        except requests.exceptions.Timeout:
            logger.warning(f"OpenRouter timeout (attempt {attempt+1})")
        except requests.exceptions.ConnectionError:
            logger.warning(f"OpenRouter connection error (attempt {attempt+1})")
        except Exception as e:
            logger.warning(f"OpenRouter unexpected error: {e}")
            break

    return {'success': False, 'source': 'fallback'}
