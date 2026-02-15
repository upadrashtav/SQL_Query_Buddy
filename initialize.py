#!/usr/bin/env python
"""
Initialize SQL Query Buddy Application
This script sets up the vector store with database schema information.
Run this before starting the application for the first time.
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from vector_store_manager import VectorStoreManager
from schema_manager import SchemaManager
from config import MYSQL_DATABASE


def main():
    """Initialize the application."""
    print("=" * 70)
    print("SQL Query Buddy - Initialization Script")
    print("=" * 70)
    
    # Step 1: Check database connection
    print("\n[1/3] Checking database connection...")
    try:
        schema_manager = SchemaManager()
        tables = schema_manager.get_all_tables()
        print(f"✅ Connected to database: {MYSQL_DATABASE}")
        print(f"✅ Found {len(tables)} tables: {', '.join(tables)}")
    except Exception as e:
        print(f"❌ Error connecting to database: {e}")
        print("\nPlease ensure:")
        print("  1. MySQL server is running")
        print("  2. Database 'retail_db' exists")
        print("  3. Credentials in .env file are correct")
        return False
    
    # Step 2: Extract schema information
    print("\n[2/3] Extracting database schema...")
    try:
        schema_info = schema_manager.get_all_schema_info()
        print(f"✅ Extracted schema for {len(schema_info['tables'])} tables")
        print(f"✅ Prepared {len(schema_info['example_queries'])} example queries")
    except Exception as e:
        print(f"❌ Error extracting schema: {e}")
        return False
    
    # Step 3: Build vector store
    print("\n[3/3] Building vector store for RAG retrieval...")
    try:
        vector_store = VectorStoreManager()
        vector_store.initialize_vectorstore(force_rebuild=True)
        print(f"✅ Vector store created successfully")
        
        # Test the vector store
        test_query = "customer table"
        results = vector_store.search_schema(test_query, k=2)
        print(f"✅ Vector store test successful ({len(results)} results)")
        
    except Exception as e:
        print(f"❌ Error building vector store: {e}")
        import traceback
        print(traceback.format_exc())
        return False
    
    # Success!
    print("\n" + "=" * 70)
    print("✅ Initialization Complete!")
    print("=" * 70)
    print("\nYou can now run the application with:")
    print("  python app.py")
    print("\nThe application includes:")
    print("  ✓ RAG-based schema retrieval using ChromaDB")
    print("  ✓ LLM-powered SQL generation")
    print("  ✓ Intelligent insight generation")
    print("  ✓ Conversational memory (10 turns)")
    print("  ✓ Follow-up question support")
    print("=" * 70)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
