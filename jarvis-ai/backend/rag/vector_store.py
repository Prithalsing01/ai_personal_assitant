import os
import time
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
# from langchain_ollama import OllamaEmbeddings
from dotenv import load_dotenv

load_dotenv()

class RAGVectorStore:
    def __init__(self):
        self.api_key = os.getenv("PINECONE_API_KEY")
        if not self.api_key:
            raise ValueError("PINECONE_API_KEY not found in environment variables")
        
        self.pc = Pinecone(api_key=self.api_key)
        self.index_name = "jarvis-knowledge-base"
        
        # Check if index exists, if not create it
        existing_indexes = [index.name for index in self.pc.list_indexes()]
        
        # HuggingFace embeddings use 384 dimensions for all-MiniLM-L6-v2
        expected_dimension = 384
        
        if self.index_name in existing_indexes:
            desc = self.pc.describe_index(self.index_name)
            if desc.dimension != expected_dimension:
                print(f"Index {self.index_name} has dimension {desc.dimension}, but we need {expected_dimension}. Recreating...")
                self.pc.delete_index(self.index_name)
                existing_indexes.remove(self.index_name)

        if self.index_name not in existing_indexes:
            self.pc.create_index(
                name=self.index_name,
                dimension=expected_dimension, 
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region="us-east-1"
                )
            )
            while not self.pc.describe_index(self.index_name).status['ready']:
                time.sleep(1)

        from langchain_huggingface import HuggingFaceEmbeddings
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

        self.vector_store = PineconeVectorStore(
            index_name=self.index_name,
            embedding=self.embeddings,
            pinecone_api_key=self.api_key
        )

    def add_text(self, text, metadata=None):
        """Adds text to the vector store."""
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_text(text)
        
        self.vector_store.add_texts(chunks, metadatas=[metadata] * len(chunks) if metadata else None)

    def get_retriever(self):
        return self.vector_store.as_retriever()
