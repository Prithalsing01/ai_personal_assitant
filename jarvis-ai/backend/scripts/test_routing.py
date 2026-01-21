import sys
import os

# Add project root to sys.path BEFORE other imports
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from backend.agents.jarvis_agent import app
from langchain_core.messages import HumanMessage

def test_query(query: str):
    print(f"\n--- Testing Query: '{query}' ---")
    inputs = {"messages": [HumanMessage(content=query)]}
    for chunk in app.stream(inputs, stream_mode="updates"):
        for node, values in chunk.items():
            if node == "agent":
                msg = values["messages"][-1]
                if msg.tool_calls:
                    print(f"🛠️  Agent called tools: {[t['name'] for t in msg.tool_calls]}")
                else:
                    print(f"✍️  Agent responded directly: {msg.content[:100]}...")
            elif node == "tools":
                print(f"✅ Tools executed")

if __name__ == "__main__":
    test_queries = [
        "hi",
        "what is 15 * 24?",
        "what are the latest news about SpaceX?",
        "Tell me about the history of the Eiffel Tower",
        "Search my history for the content I scraped earlier about machine learning"
    ]
    
    for q in test_queries:
        test_query(q)
