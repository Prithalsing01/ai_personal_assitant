import requests
from bs4 import BeautifulSoup
from langchain.tools import tool
from backend.rag.vector_store import RAGVectorStore
from backend.logger import logger

# Initialize Vector Store
try:
    vector_store = RAGVectorStore()
except Exception as e:
    logger.warning(f"⚠️ Vector Store could not initialize in scraper: {e}")
    vector_store = None

@tool
def web_scraper(url: str) -> str:
    """
    Scrapes the content of a specific URL and adds it to the knowledge base.
    Use this when you have a URL and need to read its content.
    The content will be automatically stored in your memory for future retrieval.
    """
    logger.info(f"🌐 [LOG] Scraping URL: {url}")
    try:
        # 1. Fetch content
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # 2. Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.extract()
            
        text = soup.get_text()
        
        # Clean text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        clean_text = '\n'.join(chunk for chunk in chunks if chunk)
        
        # 3. Add to Knowledge Base (Pinecone)
        if vector_store:
            logger.info(f"💾 [LOG] Adding {len(clean_text)} characters to Knowledge Base...")
            vector_store.add_text(clean_text, metadata={"source": url})
            status_msg = "Content scraped and added to knowledge base."
        else:
            status_msg = "Content scraped but knowledge base unavailable."

        logger.info("✅ [LOG] Scraping successful.")
        # Return a preview (first 2000 chars) to the agent so it can answer immediately if short, 
        # or it will know to use retrieval for more details.
        return f"{status_msg}\n\nPreview:\n{clean_text[:2000]}..."
        
    except Exception as e:
        logger.error(f"❌ [LOG] Scraping failed: {e}")
        return f"Error scraping URL: {e}"
