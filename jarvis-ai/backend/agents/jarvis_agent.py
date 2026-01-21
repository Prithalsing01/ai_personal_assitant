from typing import TypedDict, Annotated, Sequence, List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig

from backend.llm.model import llm
from backend.prompts.system_prompt import SYSTEM_PROMPT
from backend.rag.vector_store import RAGVectorStore
from backend.logger import logger

# Initialize Vector Store
vector_store_wrapper = RAGVectorStore()
retriever = vector_store_wrapper.get_retriever()

class AgentState(TypedDict):
    messages: Sequence[BaseMessage]
    context: str
    answer: str

# Define Nodes
def retrieve_node(state: AgentState):
    messages = state["messages"]
    last_user_message = next((m.content for m in reversed(messages) if isinstance(m, HumanMessage)), "")
    
    logger.info(f"🔍 [RETRIEVE] Searching for: {last_user_message[:50]}...")
    
    # Retrieve relevant documents
    docs = retriever.invoke(last_user_message)
    context = "\n\n".join([doc.page_content for doc in docs])
    
    return {"context": context}

def generate_node(state: AgentState):
    messages = state["messages"]
    context = state["context"]
    
    logger.info("✍️ [GENERATE] Producing answer based on context...")
    
    prompt = ChatPromptTemplate.from_template(SYSTEM_PROMPT)
    chain = prompt | llm
    
    # Get the last user message to pass as the query if needed, 
    # but the prompt template already has {context}, we might need {question}
    # Let's adjust the system prompt or the invocation.
    # The prompt I wrote has {context}. Let's make sure it handles the user question too.
    
    last_user_message = next((m.content for m in reversed(messages) if isinstance(m, HumanMessage)), "")
    
    # Re-evaluating SYSTEM_PROMPT. It only has {context}. 
    # Let's add the question to the prompt.
    full_prompt = f"{SYSTEM_PROMPT}\n\nQuestion: {last_user_message}"
    
    response = llm.invoke(full_prompt.format(context=context))
    
    return {"messages": [response]}

# Build Graph
workflow = StateGraph(AgentState)

workflow.add_node("retrieve", retrieve_node)
workflow.add_node("generate", generate_node)

workflow.set_entry_point("retrieve")
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", END)

app = workflow.compile()

