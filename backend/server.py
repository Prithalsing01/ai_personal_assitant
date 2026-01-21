from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys

# Add current directory to path for direct execution
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from agents import agent_app
except ImportError:
    from .agents import agent_app

from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    messages_data = data.get("messages", [])
    project_path = data.get("project_path", "")
    
    # Reconstruct messages for LangGraph
    messages = []
    for msg in messages_data:
        if msg["type"] == "human":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["type"] == "ai":
            messages.append(AIMessage(content=msg["content"]))
    
    try:
        inputs = {
            "messages": messages,
            "project_path": project_path,
            "current_file": "",
            "docs_generated": "",
            "refactor_suggestions": ""
        }
        
        final_state = agent_app.invoke(inputs)
        
        # Extract last AI message
        ai_msg = final_state["messages"][-1]
        
        return jsonify({
            "content": ai_msg.content,
            "type": "ai"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(port=5000, debug=True)
