# Jarvis - Agentic AI Personal Assistant

An agent-based AI personal assistant built using LangChain and LangGraph.
It uses Retrieval-Augmented Generation (RAG) for knowledge-based queries and dynamically invokes tools such as web search and scraping.

## Setup

1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Setup Environment Variables:
    Create a `.env` file in `jarvis-ai/backend/`:
    ```
    PINECONE_API_KEY=your_key
    ```
3.  Run the Application:
    ```bash
    streamlit run app.py
    ```
