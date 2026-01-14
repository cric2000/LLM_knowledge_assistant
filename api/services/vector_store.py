import os
from django.conf import settings
from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

class VectorStoreService:
    _embeddings = None
    _vector_store = None

    def __init__(self):
        if VectorStoreService._embeddings is None:
            VectorStoreService._embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.embeddings = VectorStoreService._embeddings
        self.vector_store_path = settings.VECTOR_STORE_PATH
        self.index_name = "index"

    def _get_vector_store(self):
        """Loads the vector store if not already in memory."""
        if VectorStoreService._vector_store is None:
            if os.path.exists(os.path.join(self.vector_store_path, f"{self.index_name}.faiss")):
                VectorStoreService._vector_store = FAISS.load_local(
                    self.vector_store_path, 
                    self.embeddings, 
                    index_name=self.index_name,
                    allow_dangerous_deserialization=True
                )
        return VectorStoreService._vector_store

    def process_document(self, file_path):
        """Loads a document, chunks it, and adds it to the FAISS index."""
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.pdf':
            loader = PyPDFLoader(file_path)
        elif ext == '.txt':
            loader = TextLoader(file_path)
        elif ext == '.md':
            loader = UnstructuredMarkdownLoader(file_path)
        else:
            raise ValueError(f"Unsupported file extension: {ext}")

        documents = loader.load()
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = text_splitter.split_documents(documents)

        # Add source metadata to each chunk
        for chunk in chunks:
            chunk.metadata['source_file'] = os.path.basename(file_path)

        vector_store = self._get_vector_store()
        if vector_store:
            vector_store.add_documents(chunks)
        else:
            vector_store = FAISS.from_documents(chunks, self.embeddings)
            VectorStoreService._vector_store = vector_store

        vector_store.save_local(self.vector_store_path, index_name=self.index_name)
        return chunks

    def search(self, query, k=4):
        """Searches the vector store for relevant chunks."""
        vector_store = self._get_vector_store()
        if not vector_store:
            return []
        return vector_store.similarity_search(query, k=k)
