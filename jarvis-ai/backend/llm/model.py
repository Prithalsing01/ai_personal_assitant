from langchain_ollama import ChatOllama


llm = ChatOllama(
    model="llama3.1",
    temperature=0.2,
    base_url="http://localhost:11434" 
)