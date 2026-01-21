import sys
import os

# Add the project root to sys.path to allow importing from backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.vector_store import upsert_to_vector_store, init_pinecone
from dotenv import load_dotenv

load_dotenv()

def ingest_knowledge(texts: list, metadatas: list = None):
    """
    Ingests a list of texts into the Pinecone vector store.
    """
    print(f"🚀 Ingesting {len(texts)} documents into Pinecone...")
    upsert_to_vector_store(texts, metadatas)
    print("✅ Ingestion complete.")

if __name__ == "__main__":
    knowledge_base = [
        "LangGraph is a library for building stateful, multi-actor applications with LLMs, built on top of LangChain.",
        "A StateGraph in LangGraph consists of nodes and edges. Nodes represent functions, and edges represent transitions between them.",
        "Conditional edges in LangGraph allow for dynamic routing based on the current state of the application.",
        "Pinecone is a managed vector database designed for high-performance AI applications.",
        "Diligent Jarvis uses llama-text-embed-v2 for semantic mapping of codebases."
    ]
    
    init_pinecone()
    ingest_knowledge(knowledge_base)
