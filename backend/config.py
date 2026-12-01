import os
from dotenv import load_dotenv

load_dotenv()

AI_MODE = os.getenv("AI_MODE", "simulated").strip().lower()

if AI_MODE not in ["simulated", "openai"]:
    raise ValueError(f"Invalid AI_MODE: {AI_MODE}. " "Choose 'simulated' or 'openai'.")
