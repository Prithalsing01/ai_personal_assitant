from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.runnables import RunnableConfig

from backend.llm.model import llm
from backend.prompts.system_prompt import SYSTEM_PROMPT
from backend.tools.web_search import web_search
from backend.tools.web_scraper import web_scraper
from backend.rag.rag_tool import search_scraped_knowledge
from backend.logger import logger


class AgentState(TypedDict):
    messages: Sequence[BaseMessage]


tools = [web_search, web_scraper, search_scraped_knowledge]
llm_with_tools = llm.bind_tools(tools)

# Define Logic
def reason_node(state: AgentState):
    messages = state["messages"]
    last_user_message = next((m.content for m in reversed(messages) if isinstance(m, HumanMessage)), "N/A")
    logger.info(f"🤖 [REASON] Processing message: {last_user_message[:50]}...")
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="messages")
    ])
    
    chain = prompt | llm_with_tools
    
    response = chain.invoke({"messages": messages})
    
    # Ensure response content is a string (Gemini sometimes returns a list)
    if isinstance(response.content, list):
        response.content = "".join([c.get("text", "") for c in response.content if isinstance(c, dict) and c.get("type") == "text"])

    # CRITICAL: Gemini requires 'content' to be non-empty even for tool calls.
    # If content is empty/None, set it to a single space.
    if not response.content:
        response.content = " "

    if response.tool_calls:
        for tool_call in response.tool_calls:
            logger.info(f"🛠️ [TOOL CALL] Agent requested: {tool_call['name']}")
    else:
        logger.info("✍️ [AGENT] Generated final response")

    # Log history size for debugging "N/A" processing issues
    logger.info(f"📊 [DEBUG] Current message history: {len(messages)} messages")

    return {"messages": [response]}

def should_continue(state: AgentState):
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        logger.info(f"➡️ [FLOW] Continuing to tools")
        return "tools"
    logger.info("🔚 [FLOW] Agent reached END")
    return END

workflow = StateGraph(AgentState)

workflow.add_node("agent", reason_node)
workflow.add_node("tools", ToolNode(tools))

workflow.set_entry_point("agent")

workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        END: END
    }
)

workflow.add_edge("tools", "agent")

app = workflow.compile()
