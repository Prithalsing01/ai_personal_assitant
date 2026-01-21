import os
import sys
from typing import Annotated, TypedDict, List, Union
from typing_extensions import TypedDict

# Add current directory to path for direct execution
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

try:
    from tools import file_reader, list_files, code_parser, knowledge_retriever
except ImportError:
    from .tools import file_reader, list_files, code_parser, knowledge_retriever

# Define the state for the graph
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], lambda x, y: x + y]
    project_path: str
    current_file: str
    docs_generated: str
    refactor_suggestions: str

# Initialize the LLMs
llm_gemini = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
llm_llama = ChatOllama(model="llama3")

# Set active LLM (Llama for self-hosting compliance)
llm = llm_llama 

# Define tools
tools = [file_reader, list_files, code_parser, knowledge_retriever]
tool_node = ToolNode(tools)

# Doc Generation Agent Node
def doc_gen_agent(state: AgentState):
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a specialized Code Documentation Agent. Your goal is to read code files and generate high-quality Markdown documentation, including usage examples and Mermaid diagrams if applicable. Use the tools provided to read files and explore the project."),
        MessagesPlaceholder(variable_name="messages"),
    ])
    chain = prompt | llm.bind_tools(tools)
    response = chain.invoke(state)
    return {"messages": [response]}

# Refactor Suggestion Agent Node
def refactor_agent(state: AgentState):
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a Code Refactoring Agent. Your goal is to analyze code for potential improvements, performance bottlenecks, and best practices. Provide specific refactor suggestions with code snippets. Use the tools provided to access the codebase."),
        MessagesPlaceholder(variable_name="messages"),
    ])
    chain = prompt | llm.bind_tools(tools)
    response = chain.invoke(state)
    return {"messages": [response]}

# Router function
def router(state: AgentState):
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"
    if "refactor" in last_message.content.lower():
        return "refactor"
    return END

# Build the Graph
workflow = StateGraph(AgentState)
workflow.add_node("doc_gen", doc_gen_agent)
workflow.add_node("refactor", refactor_agent)
workflow.add_node("tools", tool_node)
workflow.set_entry_point("doc_gen")
workflow.add_edge("tools", "doc_gen")
workflow.add_conditional_edges("doc_gen", router, {"tools": "tools", "refactor": "refactor", END: END})
workflow.add_edge("refactor", END)

# Compile the graph
agent_app = workflow.compile()
