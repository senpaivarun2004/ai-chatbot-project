#!/usr/bin/env python3
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# Fail fast if the key is missing so you don't waste an API call
if not os.getenv("GEMINI_API_KEY"):
    print("GEMINI_API_KEY not set in environment or .env")
    sys.exit(1)

# The client automatically picks up the 'GEMINI_API_KEY' from the environment
client = genai.Client()

# Get message from command line arguments or use default
message = "Hello — connectivity test." if len(sys.argv) < 2 else " ".join(sys.argv[1:])

try:
    # Cleanly separate the system instruction from the user's message
    resp = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=message,
        config=types.GenerateContentConfig(
            system_instruction="You are a concise test assistant. Reply briefly.",
            temperature=0.0, # 0.0 is perfect for testing as it forces deterministic, straightforward answers
        )
    )
    print("AI Reply:\n", resp.text)
except Exception as e:
    print("Error connecting to AI:", e)