import streamlit as st
import os
import sys

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from langchain_core.messages import HumanMessage, AIMessage
from backend.agents.jarvis_agent import app as agent_app
from backend.logger import logger

st.set_page_config(page_title="Jarvis AI", page_icon="🤖", layout="wide")

st.title("🤖 Jarvis - Agentic AI Personal Assistant")
st.markdown("RAG • Web Search • Web Scraping • Agent Graph")

if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:
    if isinstance(message, HumanMessage):
        with st.chat_message("user"):
            st.markdown(message.content)
    elif isinstance(message, AIMessage):
        with st.chat_message("assistant"):
            st.markdown(message.content)


if prompt := st.chat_input("How can I help you today?"):
    logger.info(f"👤 [USER]: {prompt}")
    st.session_state.messages.append(HumanMessage(content=prompt))
    with st.chat_message("user"):
        st.markdown(prompt)
        
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        # Container for status updates
        status_container = st.status("Processing...", expanded=True)
        
        try:
            inputs = {"messages": st.session_state.messages}
            
            # Use stream to get intermediate steps
            stream = agent_app.stream(inputs, stream_mode="updates")
            
            for chunk in stream:
                # Chunk is a dict with node name as key (e.g., 'agent', 'tools')
                for node, values in chunk.items():
                    if node == "agent":
                        # Check if agent is calling a tool
                        last_msg = values["messages"][-1]
                        if last_msg.tool_calls:
                            for tool_call in last_msg.tool_calls:
                                status_container.write(f"🛠️ **Calling Tool:** `{tool_call['name']}`")
                        else:
                            # Final response content
                            content = last_msg.content
                            if isinstance(content, list):
                                # Extract text from content list (Gemini style)
                                full_response = "".join([c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"])
                            else:
                                full_response = content
                                
                            message_placeholder.markdown(full_response)
                            
                    elif node == "tools":
                        # Tool output
                        status_container.write("✅ **Tool Executed**")
                        # Optional: Show tool output details
                        # tools_output = values["messages"][-1].content
                        # status_container.code(tools_output[:200] + "...")

            status_container.update(label="Complete", state="complete", expanded=False)
            
            # Save to history
            logger.info(f"📝 [LOG] Final Response Length: {len(full_response)} chars")
            st.session_state.messages.append(AIMessage(content=full_response))
            
        except Exception as e:
            status_container.update(label="Error", state="error")
            st.error(f"An error occurred: {e}")


with st.sidebar:
    st.header("Capabilities")
    st.write("- **Web Search**: DuckDuckGo")
    st.write("- **Web Scraping**: BeautifulSoup + Pinecone")
    st.write("- **RAG**: Llama 3 + Pinecone")
    
    st.divider()
    st.info("Ensure Ollama is running: `ollama run llama3`")
    st.info("Ensure Pinecone API Key is set in .env")
