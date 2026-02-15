# Vector Store Manager - RAG Retriever using FAISS for Schema Information
from typing import List, Dict
import os
import pickle
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from schema_manager import SchemaManager
from config import OPENAI_API_KEY, VECTOR_STORE_PATH, TOP_K_RESULTS


class VectorStoreManager:
    """Manages vector store for schema RAG retrieval using FAISS."""
    
    def __init__(self, persist_directory: str = None):
        """Initialize the vector store manager.
        
        Args:
            persist_directory: Path to persist the vector store
        """
        self.persist_directory = persist_directory or str(VECTOR_STORE_PATH)
        self.index_path = os.path.join(self.persist_directory, "faiss_index")
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=OPENAI_API_KEY,
            model="text-embedding-ada-002"
        )
        self.vectorstore = None
        self.schema_manager = SchemaManager()
        
    def _create_documents_from_schema(self) -> List[Document]:
        """Create LangChain documents from database schema information."""
        documents = []
        schema_info = self.schema_manager.get_all_schema_info()
        
        # Create documents for each table
        for table_name, table_info in schema_info["tables"].items():
            # Document 1: Table DDL
            ddl_doc = Document(
                page_content=f"Table DDL for {table_name}:\n{table_info['ddl']}",
                metadata={
                    "type": "ddl",
                    "table": table_name,
                    "database": schema_info["database"]
                }
            )
            documents.append(ddl_doc)
            
            # Document 2: Table Description with columns and relationships
            desc_doc = Document(
                page_content=table_info['description'],
                metadata={
                    "type": "description",
                    "table": table_name,
                    "database": schema_info["database"]
                }
            )
            documents.append(desc_doc)
            
            # Document 3: Detailed column information
            columns_text = f"Detailed columns for {table_name}:\n"
            for col in table_info['columns']:
                col_text = f"{col['COLUMN_NAME']}: {col['DATA_TYPE']}"
                if col['COLUMN_KEY']:
                    col_text += f" (Key: {col['COLUMN_KEY']})"
                if col['COLUMN_COMMENT']:
                    col_text += f" - {col['COLUMN_COMMENT']}"
                columns_text += f"  - {col_text}\n"
            
            col_doc = Document(
                page_content=columns_text,
                metadata={
                    "type": "columns",
                    "table": table_name,
                    "database": schema_info["database"]
                }
            )
            documents.append(col_doc)
            
            # Document 4: Relationships
            if table_info['relationships']:
                rel_text = f"Foreign key relationships for {table_name}:\n"
                for rel in table_info['relationships']:
                    rel_text += f"  - {rel['COLUMN_NAME']} references {rel['REFERENCED_TABLE_NAME']}.{rel['REFERENCED_COLUMN_NAME']}\n"
                
                rel_doc = Document(
                    page_content=rel_text,
                    metadata={
                        "type": "relationships",
                        "table": table_name,
                        "database": schema_info["database"]
                    }
                )
                documents.append(rel_doc)
        
        # Create documents for example queries
        for example in schema_info["example_queries"]:
            example_text = f"""Example Query: {example['description']}
Tables used: {example['tables']}

SQL Query:
{example['sql']}

This query demonstrates how to:
- {example['description']}
- Use tables: {example['tables']}
"""
            
            example_doc = Document(
                page_content=example_text,
                metadata={
                    "type": "example",
                    "description": example['description'],
                    "tables": example['tables'],
                    "database": schema_info["database"]
                }
            )
            documents.append(example_doc)
        
        return documents
    
    def initialize_vectorstore(self, force_rebuild: bool = False):
        """Initialize or load the vector store.
        
        Args:
            force_rebuild: If True, rebuild the vector store from scratch
        """
        # Check if vector store already exists
        if os.path.exists(self.index_path) and not force_rebuild:
            print(f"Loading existing vector store from {self.index_path}")
            self.vectorstore = FAISS.load_local(
                self.index_path,
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            print(f"Vector store loaded successfully")
        else:
            print("Creating new vector store from schema...")
            os.makedirs(self.persist_directory, exist_ok=True)
            documents = self._create_documents_from_schema()
            print(f"Created {len(documents)} documents from schema")
            
            # Create vector store
            self.vectorstore = FAISS.from_documents(
                documents=documents,
                embedding=self.embeddings
            )
            # Save the index
            self.vectorstore.save_local(self.index_path)
            print(f"Vector store created and saved to {self.index_path}")
    
    def get_retriever(self, k: int = None):
        """Get a retriever for the vector store.
        
        Args:
            k: Number of documents to retrieve
            
        Returns:
            VectorStoreRetriever instance
        """
        if self.vectorstore is None:
            self.initialize_vectorstore()
        
        k = k or TOP_K_RESULTS
        return self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )
    
    def search_schema(self, query: str, k: int = None) -> List[Document]:
        """Search the schema using semantic similarity.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of relevant documents
        """
        if self.vectorstore is None:
            self.initialize_vectorstore()
        
        k = k or TOP_K_RESULTS
        results = self.vectorstore.similarity_search(query, k=k)
        return results
    
    def search_with_score(self, query: str, k: int = None) -> List[tuple]:
        """Search the schema with similarity scores.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of (Document, score) tuples
        """
        if self.vectorstore is None:
            self.initialize_vectorstore()
        
        k = k or TOP_K_RESULTS
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        return results
    
    def get_relevant_context(self, query: str, k: int = None) -> str:
        """Get relevant schema context as formatted text.
        
        Args:
            query: User query
            k: Number of documents to retrieve
            
        Returns:
            Formatted context string
        """
        results = self.search_schema(query, k=k)
        
        context = "=== Relevant Database Schema Information ===\n\n"
        for i, doc in enumerate(results, 1):
            context += f"--- Context {i} ({doc.metadata.get('type', 'unknown')}) ---\n"
            context += doc.page_content + "\n\n"
        
        return context
    
    def clear_vectorstore(self):
        """Clear the vector store."""
        if os.path.exists(self.persist_directory):
            import shutil
            shutil.rmtree(self.persist_directory)
            print(f"Vector store cleared from {self.persist_directory}")
        self.vectorstore = None


if __name__ == "__main__":
    # Test the vector store manager
    print("=== Initializing Vector Store Manager ===")
    manager = VectorStoreManager()
    
    print("\n=== Building Vector Store ===")
    manager.initialize_vectorstore(force_rebuild=True)
    
    print("\n=== Testing Search ===")
    test_queries = [
        "How to find top customers by spending?",
        "What are the customer table columns?",
        "Show me queries about products and sales"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        results = manager.search_schema(query, k=2)
        for i, doc in enumerate(results, 1):
            print(f"\nResult {i} ({doc.metadata.get('type')}):")
            print(doc.page_content[:200] + "...")
