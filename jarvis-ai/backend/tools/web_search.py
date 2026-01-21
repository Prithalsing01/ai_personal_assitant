from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from backend.logger import logger

# Initialize the search wrapper
search = DuckDuckGoSearchRun()

@tool
def web_search(query: str) -> str:
    """
    Search the web ONLY for current, real-time information or specific news 
    that you could not possibly know from your internal training data.
    """
    logger.info(f"🔍 [LOG] Web Search Query: {query}")
    try:
        return search.invoke(query)
    except Exception as e:
        logger.error(f"❌ [LOG] Web Search Error: {e}")
        return f"Error during web search: {e}"
