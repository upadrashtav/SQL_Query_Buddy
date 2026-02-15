#!/usr/bin/env python
"""
Test Suite for SQL Query Buddy
Tests all major components to ensure everything works correctly.
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_database_connection():
    """Test database connectivity."""
    print("\n" + "="*70)
    print("TEST 1: Database Connection")
    print("="*70)
    
    try:
        from dbscripts import get_connection
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM customer")
        count = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        
        print(f"✅ Database connected successfully")
        print(f"✅ Found {count} customers in database")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False


def test_schema_manager():
    """Test schema extraction."""
    print("\n" + "="*70)
    print("TEST 2: Schema Manager")
    print("="*70)
    
    try:
        from schema_manager import SchemaManager
        
        manager = SchemaManager()
        tables = manager.get_all_tables()
        print(f"✅ Found {len(tables)} tables: {', '.join(tables)}")
        
        # Test table description
        desc = manager.generate_table_description("customer")
        print(f"✅ Generated description for customer table")
        
        # Test example queries
        examples = manager.get_example_queries()
        print(f"✅ Retrieved {len(examples)} example queries")
        
        return True
    except Exception as e:
        print(f"❌ Schema manager test failed: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def test_vector_store():
    """Test vector store initialization and search."""
    print("\n" + "="*70)
    print("TEST 3: Vector Store")
    print("="*70)
    
    try:
        from vector_store_manager import VectorStoreManager
        
        manager = VectorStoreManager()
        manager.initialize_vectorstore()
        
        print(f"✅ Vector store initialized")
        
        # Test search
        results = manager.search_schema("customer table columns", k=2)
        print(f"✅ Search returned {len(results)} results")
        
        if results:
            print(f"   First result type: {results[0].metadata.get('type')}")
        
        return True
    except Exception as e:
        print(f"❌ Vector store test failed: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def test_sql_generator():
    """Test SQL generation."""
    print("\n" + "="*70)
    print("TEST 4: SQL Generator")
    print("="*70)
    
    try:
        from sql_generator import SQLGenerator
        from vector_store_manager import VectorStoreManager
        
        # Initialize vector store manager
        vector_manager = VectorStoreManager()
        vector_manager.initialize_vectorstore()
        
        generator = SQLGenerator(vector_manager)
        
        test_question = "Show me the top 3 customers by total spending"
        result = generator.generate_sql(test_question)
        
        print(f"✅ SQL generated successfully")
        print(f"   Question: {test_question}")
        print(f"   SQL: {result['sql_query'][:100]}...")
        print(f"   Tables used: {', '.join(result['tables_used'])}")
        
        return True
    except Exception as e:
        print(f"❌ SQL generator test failed: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def test_insight_generator():
    """Test insight generation."""
    print("\n" + "="*70)
    print("TEST 5: Insight Generator")
    print("="*70)
    
    try:
        from insight_generator import InsightGenerator
        
        generator = InsightGenerator()
        
        # Mock data
        test_question = "Top customers"
        test_sql = "SELECT name, total FROM customer ORDER BY total DESC LIMIT 3"
        test_results = [
            {"name": "John Doe", "total": 5000},
            {"name": "Jane Smith", "total": 4500},
            {"name": "Bob Johnson", "total": 4000}
        ]
        
        insights = generator.generate_insights(test_question, test_sql, test_results)
        print(f"✅ Insights generated successfully")
        print(f"   Preview: {insights[:100]}...")
        
        explanation = generator.explain_query(test_question, test_sql)
        print(f"✅ Query explanation generated")
        
        summary = generator.generate_summary(test_question, test_sql, test_results)
        print(f"✅ Summary: {summary}")
        
        return True
    except Exception as e:
        print(f"❌ Insight generator test failed: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def test_conversation_memory():
    """Test conversation memory."""
    print("\n" + "="*70)
    print("TEST 6: Conversation Memory")
    print("="*70)
    
    try:
        from conversation_memory import ConversationMemory
        
        memory = ConversationMemory(max_turns=5)
        
        # Add test turns
        memory.add_turn(
            question="Show top customers",
            sql_query="SELECT * FROM customer ORDER BY total DESC LIMIT 10",
            results_count=10,
            summary="Retrieved top 10 customers"
        )
        
        memory.add_turn(
            question="What about California?",
            sql_query="SELECT * FROM customer WHERE region='CA' ORDER BY total DESC LIMIT 10",
            results_count=5,
            summary="Retrieved California customers"
        )
        
        print(f"✅ Added 2 conversation turns")
        print(f"✅ Memory contains {len(memory)} turns")
        
        # Test follow-up detection
        is_follow_up = memory.detect_follow_up("Show more details")
        print(f"✅ Follow-up detection works: {is_follow_up}")
        
        stats = memory.get_statistics()
        print(f"✅ Statistics: {stats['total_turns']} turns")
        
        return True
    except Exception as e:
        print(f"❌ Conversation memory test failed: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def test_query_service():
    """Test end-to-end query service."""
    print("\n" + "="*70)
    print("TEST 7: Query Service (End-to-End)")
    print("="*70)
    
    try:
        from query_service import QueryService
        
        service = QueryService(max_memory_turns=5)
        
        # Test a simple query
        test_question = "Show me 3 customers"
        result = service.process_query(test_question)
        
        if result["error"]:
            print(f"❌ Query execution error: {result['error']}")
            return False
        
        print(f"✅ Query processed successfully")
        print(f"   Question: {test_question}")
        print(f"   SQL: {result['sql_query'][:80]}...")
        print(f"   Results: {len(result['results'])} rows")
        print(f"   Execution time: {result['execution_time']}s")
        
        # Test follow-up
        test_follow_up = "Show 5 more"
        result2 = service.process_query(test_follow_up)
        
        print(f"✅ Follow-up query processed")
        print(f"   Detected as follow-up: {result2['is_follow_up']}")
        
        return True
    except Exception as e:
        print(f"❌ Query service test failed: {e}")
        import traceback
        print(traceback.format_exc())
        return False


def main():
    """Run all tests."""
    print("="*70)
    print("SQL Query Buddy - Component Test Suite")
    print("="*70)
    print("\nThis will test all major components of the application.")
    print("Please ensure the database is set up and initialized.\n")
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Schema Manager", test_schema_manager),
        ("Vector Store", test_vector_store),
        ("SQL Generator", test_sql_generator),
        ("Insight Generator", test_insight_generator),
        ("Conversation Memory", test_conversation_memory),
        ("Query Service", test_query_service),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ Unexpected error in {test_name}: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\n{passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! The application is ready to use.")
        print("\nRun 'python app.py' to start the application.")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        print("Make sure you have:")
        print("  1. Set up the database (python dbscripts.py)")
        print("  2. Initialized the vector store (python initialize.py)")
        print("  3. Configured .env with correct credentials")
    
    print("="*70)
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
