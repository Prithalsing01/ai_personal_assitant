import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

# Previous Ollama configuration
from langchain_ollama import ChatOllama
llm = ChatOllama(
    model="llama3.1",
    temperature=0.2,
    base_url="http://localhost:11434" 
)

# llm = ChatGoogleGenerativeAI(
#     model="gemini-flash-lite-latest",
#     temperature=0.2,
#     google_api_key=os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
# )
