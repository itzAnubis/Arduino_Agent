import sys
from langchain_google_genai import ChatGoogleGenerativeAI
from . import config
import os
import dotenv
dotenv.load_dotenv()

def get_llm(temperature: float):
    """Returns an LLM instance with the specified temperature."""
    try:
        api_key = os.environ.get("GOOGLE_API_KEY")
        print
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment or .env file.")
        print(f"Initializing LLM with model: {config.DEFAULT_MODEL}")
        return ChatGoogleGenerativeAI(model=config.DEFAULT_MODEL, temperature=temperature, api_key=api_key)
    except Exception as e:
        print(f"Error initializing LLM: {e}")
        sys.exit(1)
