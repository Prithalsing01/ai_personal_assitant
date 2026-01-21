from langchain.tools import tool
from backend.rag.vector_store import RAGVectorStore
from backend.logger import logger

try:
    vector_store = RAGVectorStore()
except Exception as e:
    logger.warning(f"⚠️ RAG Store could not initialize (likely missing API KEY): {e}")
    vector_store = None

@tool
def search_local_memory(query: str) -> str:
    """
    Search your internal memory (Pinecone) for documents you have previously scraped.
    Use this to recall details from specific URLs you read earlier.
    If this returns no results, you should try `web_search`.
    """
    logger.info(f"🧠 [LOG] Searching Local Memory for: {query}")
    if not vector_store:
        return "Error: Knowledge base not active."
        
    retriever = vector_store.get_retriever()
    docs = retriever.invoke(query)
    
    if not docs:
        logger.warning("⚠️ [LOG] No relevant docs in memory.")
        return "No relevant information found in memory. Please try `web_search`."
    
    logger.info(f"📚 [LOG] Found {len(docs)} relevant chunks.")
    # Format docs
    result = "\n\n".join([d.page_content for d in docs])
    return result
