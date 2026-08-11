import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("LLM_API_KEY")
)

response = client.models.generate_content(
    model=os.getenv("LLM_MODEL"),
    contents="What is Python? Answer in one simple sentence."
)

print(response.text)