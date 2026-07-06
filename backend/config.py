"""
Centralized configuration — all constants in one place.
Values loaded from .env where sensitive.
"""
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# API
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL   = os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-20b:free")
OPENROUTER_URL     = "https://openrouter.ai/api/v1/chat/completions"

# Dataset
CSV_PATH = os.path.join(os.path.dirname(__file__), "groundwater_data.csv")
TOTAL_TN_TALUKS = 385          # Total taluks in Tamil Nadu

# Groundwater thresholds (usage %)
THRESHOLD_OVER_EXPLOITED = 100
THRESHOLD_CRITICAL       = 90
THRESHOLD_SEMI_CRITICAL  = 70

# NLP cache
NLP_CACHE_MAX = 200
NLP_TIMEOUT   = 8              # seconds
NLP_RETRIES   = 2

# Prediction
PREDICTION_MIN_YEARS = 3       # Minimum years needed for prediction
