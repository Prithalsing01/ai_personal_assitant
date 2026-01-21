import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv

load_dotenv()

# Ensure PINECONE_API_KEY is in environment
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "code-doc-generator"

def get_embeddings():
    """Initializes and returns HuggingFace embeddings."""
    # Use the NVIDIA model as requested previously
    return HuggingFaceEmbeddings(model_name="nvidia/llama-3_2-nv-embedqa-1b-v2")

def init_pinecone():
    """Initializes Pinecone client and creates index if it doesn't exist."""
    pc = Pinecone(api_key=PINECONE_API_KEY)
    
    if INDEX_NAME not in pc.list_indexes().names():
        pc.create_index(
            name=INDEX_NAME,
            dimension=1024, # Updated to match llama-text-embed-v2
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            )
        )
    return pc.Index(INDEX_NAME)

def get_vector_store():
    """Returns the Pinecone vector store instance."""
    embeddings = get_embeddings()
    return PineconeVectorStore(index_name=INDEX_NAME, embedding=embeddings)

def upsert_to_vector_store(texts: list, metadatas: list = None):
    """Upserts texts and metadatas to Pinecone."""
    embeddings = get_embeddings()
    docsearch = PineconeVectorStore.from_texts(
        texts, 
        embeddings, 
        index_name=INDEX_NAME,
        metadatas=metadatas
    )
    return docsearch

def query_vector_store(query: str, k: int = 3):
    """Queries the Pinecone vector store."""
    vector_store = get_vector_store()
    docs = vector_store.similarity_search(query, k=k)
    return docs
