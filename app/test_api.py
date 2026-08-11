import os
from dotenv import load_dotenv

load_dotenv()

print("API key found:", bool(os.getenv("LLM_API_KEY")))
print("Model:", os.getenv("LLM_MODEL"))