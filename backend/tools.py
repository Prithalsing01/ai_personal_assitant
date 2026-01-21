import os
import sys
import ast
from typing import List, Dict
from langchain_core.tools import tool

# Add current directory to path for direct execution
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from vector_store import query_vector_store
except ImportError:
    from .vector_store import query_vector_store

@tool
def file_reader(file_path: str) -> str:
    """Reads the content of a file from the local filesystem."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

@tool
def list_files(directory: str) -> List[str]:
    """Lists all files in a given directory recursively."""
    file_list = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            file_list.append(os.path.join(root, file))
    return file_list

@tool
def code_parser(file_content: str) -> Dict[str, List[str]]:
    """Parses Python code content to extract function and class names."""
    try:
        tree = ast.parse(file_content)
        functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        return {"functions": functions, "classes": classes}
    except Exception as e:
        return {"error": str(e)}

@tool
def knowledge_retriever(query: str) -> str:
    """
    Queries the Pinecone knowledge database for relevant technical information
    or library documentation to help with code analysis and refactoring.
    """
    try:
        docs = query_vector_store(query, k=3)
        if not docs:
            return "No relevant knowledge found in the database."
        
        context = "\n---\n".join([doc.page_content for doc in docs])
        return f"Retrieved context from Knowledge Base:\n{context}"
    except Exception as e:
        return f"Error retrieving from knowledge base: {str(e)}"
