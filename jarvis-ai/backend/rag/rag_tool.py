from langchain.tools import tool
from backend.rag.vector_store import RAGVectorStore
from backend.logger import logger

try:
    vector_store = RAGVectorStore()
except Exception as e:
    logger.warning(f"⚠️ RAG Store could not initialize (likely missing API KEY): {e}")
    vector_store = None

@tool
def search_scraped_knowledge(query: str) -> str:
    """
    Search documents you have previously scraped (e.g., from URLs).
    Use this ONLY if the user specifically asks about previously read content 
    or if the information is likely to be in the specific URLs you have indexed.
    This is NOT for general conversation history.
    """
    logger.info(f"🧠 [LOG] Searching Scraped Knowledge for: {query}")
    if not vector_store:
        return "Error: Knowledge base not active."
        
    retriever = vector_store.get_retriever()
    docs = retriever.invoke(query)
    
    if not docs:
        logger.warning("⚠️ [LOG] No relevant docs in knowledge base.")
        return "No relevant information found in the knowledge base."
    
    logger.info(f"📚 [LOG] Found {len(docs)} relevant chunks.")
    # Format docs
    result = "\n\n".join([d.page_content for d in docs])
    return result
