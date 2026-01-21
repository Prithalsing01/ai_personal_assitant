from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from backend.logger import logger

# Initialize the search wrapper
search = DuckDuckGoSearchRun()

@tool
def web_search(query: str) -> str:
    """
    Search the web for current information or specific topics.
    Use this when you don't know the answer or need to find a URL to scrape.
    """
    logger.info(f"🔍 [LOG] Web Search Query: {query}")
    try:
        return search.invoke(query)
    except Exception as e:
        logger.error(f"❌ [LOG] Web Search Error: {e}")
        return f"Error during web search: {e}"
