
from nqis.knowledge_base import train_knowledge_base, retrieve_context
import os

def test_train_and_retrieve_mock(monkeypatch):
    # Mock OpenAIEmbeddings
    class MockEmbeddings:
        def __init__(self, model): pass
        def embed_documents(self, texts):
            # Return same vector for simplicity
            return [[0.1] * 1536 for _ in texts]
        def embed_query(self, text):
            return [0.1] * 1536

    # Mock FAISS
    class MockVectorStore:
        def save_local(self, path): pass
        @classmethod
        def from_documents(cls, docs, embedding): return cls()
        @classmethod
        def load_local(cls, path, embedding, allow_dangerous_deserialization=True): return cls()
        def similarity_search(self, query, k=3):
            # Return dummy docs
            from langchain_core.documents import Document
            return [Document(page_content="Philosophy Context 1")]

    monkeypatch.setattr("nqis.knowledge_base.OpenAIEmbeddings", MockEmbeddings)
    monkeypatch.setattr("nqis.knowledge_base.FAISS", MockVectorStore)
    
    # Mock DirectoryLoader to avoid filesystem dependency
    class MockLoader:
        def load(self):
            from langchain_core.documents import Document
            return [Document(page_content="Some content")]

    # We need to mock the creation of loaders in train_knowledge_base
    # This is tricky without changing code or using complex mock. 
    # Let's just create a temporary dir with a file.
    
    os.makedirs("data/test_temp", exist_ok=True)
    with open("data/test_temp/note.txt", "w") as f:
        f.write("Test Note")
        
    # We also need to mock os.path.isdir/exists if we didn't create it, but we did.
    
    # Run Train
    msg = train_knowledge_base("data/test_temp")
    assert "trained successfully" in msg
    
    # Run Retrieve (mocking existence of vector store)
    monkeypatch.setattr("os.path.exists", lambda x: True) 
    
    context = retrieve_context("query")
    assert "Philosophy Context 1" in context

    # Cleanup
    import shutil
    try:
        shutil.rmtree("data/test_temp")
    except:
        pass
