import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
MODEL="nvidia/nemotron-3-ultra-550b-a55b:free"

client=OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

