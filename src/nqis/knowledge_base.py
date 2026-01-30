
import os
from typing import List
from langchain_community.document_loaders import DirectoryLoader, TextLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.vectorstores import FAISS

VECTOR_STORE_PATH = "data/vectorstore"

def train_knowledge_base(directory: str):
    """
    Ingests text/markdown files from directory and builds/updates the FAISS index.
    """
    if not os.path.isdir(directory):
        return f"Error: Directory not found: {directory}"

    print(f"Loading documents from {directory}...")
    # Load both txt and md
    loaders = [
        DirectoryLoader(directory, glob="**/*.txt", loader_cls=TextLoader),
        DirectoryLoader(directory, glob="**/*.md", loader_cls=TextLoader) # Use TextLoader for MD to keep it simple
    ]
    
    docs = []
    for loader in loaders:
        docs.extend(loader.load())
    
    if not docs:
        return "No documents found."

    print(f"Loaded {len(docs)} documents. Splitting...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    
    print(f"Created {len(splits)} chunks. Embedding...")
    from nqis.llm import GeminiEmbeddings
    embeddings = GeminiEmbeddings()
    
    vectorstore = FAISS.from_documents(splits, embeddings)
    
    # Ensure data directory exists
    os.makedirs(os.path.dirname(VECTOR_STORE_PATH), exist_ok=True)
    vectorstore.save_local(VECTOR_STORE_PATH)
    
    return f"Knowledge Base trained successfully! Saved to {VECTOR_STORE_PATH}"

def retrieve_context(query: str, k: int = 3) -> str:
    """
    Retrieves top-k relevant context chunks for the query.
    Returns a combined string of context.
    """
    if not os.path.exists(VECTOR_STORE_PATH):
        return ""
        
    try:
        from nqis.llm import GeminiEmbeddings
        embeddings = GeminiEmbeddings()
        vectorstore = FAISS.load_local(VECTOR_STORE_PATH, embeddings, allow_dangerous_deserialization=True)
        
        docs = vectorstore.similarity_search(query, k=k)
        
        context_str = "\n---\n".join([d.page_content for d in docs])
        return context_str
    except Exception as e:
        print(f"Error retrieving context: {e}")
        return ""
