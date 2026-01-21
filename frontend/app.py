import streamlit as st
import os
import requests
from langchain_core.messages import HumanMessage, AIMessage

# API Endpoint (Flask should be running)
BACKEND_URL = "http://localhost:5000/chat"

# Page Configuration
st.set_page_config(page_title="Diligent Jarvis", layout="wide", page_icon="🤖")

# Custom CSS for Premium Look
st.markdown("""
    <style>
    .stApp {
        background-color: #0e1117;
        color: #e0e0e0;
    }
    .stTextInput > div > div > input {
        background-color: #1e2128;
        color: #ffffff;
        border: 1px solid #3e4451;
    }
    .chat-bubble {
        padding: 1.5rem;
        border-radius: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .user-bubble {
        background-color: #2b3a55;
        border-left: 4px solid #4a90e2;
    }
    .assistant-bubble {
        background-color: #1a1c23;
        border-left: 4px solid #ff4b4b;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🛡️ Diligent Jarvis")
st.markdown("### Advanced AI Code Documentation & Refactoring Assistant")

# Sidebar
with st.sidebar:
    st.header("⚙️ System Control")
    project_path = st.text_input("📁 Project Directory", placeholder="e.g., C:/Projects/MyCode")
    st.divider()
    st.status("Backend Connection", state="running" if requests.get("http://localhost:5000/").status_code == 200 else "error" if True else "running") # Quick health check
    st.info("💡 Pro Tip: Ask for Mermaid diagrams or refactor suggestions for specific files.")

# Session State for Messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Messages
for msg in st.session_state.messages:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(msg.content)

# Input
if prompt := st.chat_input("How can I help with your codebase today?"):
    st.session_state.messages.append(HumanMessage(content=prompt))
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.spinner("🧠 Jarvis is analyzing..."):
        try:
            # Prepare payload
            serializable_messages = []
            for m in st.session_state.messages:
                m_type = "human" if isinstance(m, HumanMessage) else "ai"
                serializable_messages.append({"content": m.content, "type": m_type})
            
            payload = {"messages": serializable_messages, "project_path": project_path}
            
            response = requests.post(BACKEND_URL, json=payload)
            response.raise_for_status()
            ai_data = response.json()
            
            ai_content = ai_data.get("content", "Error: No response content.")
            st.session_state.messages.append(AIMessage(content=ai_content))
            
            with st.chat_message("assistant"):
                st.markdown(ai_content)
                
        except Exception as e:
            st.error(f"📡 Connection Failed: {str(e)}")
            st.warning("Please ensure the Flask backend (`backend/server.py`) is running.")

# Workspace Tabs
tab1, tab2 = st.tabs(["💬 Chat", "🎨 Visualization"])
with tab2:
    st.info("Visualizations like Mermaid diagrams will be highlighted here in future updates.")
