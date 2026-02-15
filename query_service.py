# Query Service - Orchestrates all components for end-to-end query processing
from typing import Dict, Any, List
import mysql.connector
import pandas as pd
from vector_store_manager import VectorStoreManager
from sql_generator import SQLGenerator
from insight_generator import InsightGenerator
from conversation_memory import ConversationMemory
from config import MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE
from utils.validators import validate_sql_safety


class QueryService:
    """Orchestrates the complete query processing pipeline."""
    
    def __init__(self, max_memory_turns: int = 10):
        """Initialize the query service.
        
        Args:
            max_memory_turns: Maximum conversation turns to keep in memory
        """
        print("Initializing Query Service components...")
        
        # Initialize vector store
        self.vector_store_manager = VectorStoreManager()
        self.vector_store_manager.initialize_vectorstore()
        
        # Initialize generators
        self.sql_generator = SQLGenerator(self.vector_store_manager)
        self.insight_generator = InsightGenerator()
        
        # Initialize conversation memory
        self.memory = ConversationMemory(max_turns=max_memory_turns)
        
        print("Query Service initialized successfully!")
    
    def get_db_connection(self):
        """Get database connection."""
        return mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
    
    def execute_sql(self, sql_query: str) -> tuple:
        """Execute SQL query and return results.
        
        Args:
            sql_query: SQL query to execute
            
        Returns:
            Tuple of (results_list, error_message)
        """
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            # Execute query
            cursor.execute(sql_query)
            
            # Fetch results
            results = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return results, None
            
        except mysql.connector.Error as e:
            return [], f"Database Error: {str(e)}"
        except Exception as e:
            return [], f"Error: {str(e)}"
    
    def process_query(self, user_question: str) -> Dict[str, Any]:
        """Process a user's natural language question end-to-end.
        
        Args:
            user_question: Natural language question from user
            
        Returns:
            Dictionary containing all results and metadata
        """
        result = {
            "question": user_question,
            "sql_query": "",
            "results": [],
            "results_df": None,
            "insights": "",
            "explanation": "",
            "optimizations": "",
            "summary": "",
            "error": None,
            "is_follow_up": False,
            "execution_time": 0
        }
        
        try:
            import time
            start_time = time.time()
            
            # Check if this is a follow-up question
            is_follow_up = self.memory.detect_follow_up(user_question)
            result["is_follow_up"] = is_follow_up
            
            # Get conversation history context
            conversation_history = ""
            if is_follow_up:
                conversation_history = self.memory.get_context_for_follow_up()
            else:
                conversation_history = self.memory.get_conversation_history(n=3)
            
            # Generate SQL query using RAG
            sql_result = self.sql_generator.generate_sql(
                question=user_question,
                conversation_history=conversation_history
            )
            
            result["sql_query"] = sql_result["sql_query"]
            result["optimizations"] = sql_result["optimizations"]
            result["tables_used"] = sql_result.get("tables_used", [])
            
            # Validate SQL for safety
            is_safe, safety_error = validate_sql_safety(result["sql_query"])
            if not is_safe:
                result["error"] = f"Security Check Failed: {safety_error}"
                return result
            
            # Execute SQL query
            query_results, db_error = self.execute_sql(result["sql_query"])
            
            if db_error:
                result["error"] = db_error
                return result
            
            result["results"] = query_results
            
            # Convert to DataFrame for better handling
            if query_results:
                result["results_df"] = pd.DataFrame(query_results)
            
            # Generate insights
            result["insights"] = self.insight_generator.generate_insights(
                question=user_question,
                sql_query=result["sql_query"],
                results=query_results
            )
            
            # Generate explanation
            result["explanation"] = self.insight_generator.explain_query(
                question=user_question,
                sql_query=result["sql_query"]
            )
            
            # Generate summary for memory
            result["summary"] = self.insight_generator.generate_summary(
                question=user_question,
                sql_query=result["sql_query"],
                results=query_results
            )
            
            # Store in conversation memory
            self.memory.add_turn(
                question=user_question,
                sql_query=result["sql_query"],
                results_count=len(query_results),
                summary=result["summary"]
            )
            
            # Calculate execution time
            result["execution_time"] = round(time.time() - start_time, 2)
            
        except Exception as e:
            result["error"] = f"Error processing query: {str(e)}"
            import traceback
            print(f"Error details: {traceback.format_exc()}")
        
        return result
    
    def get_conversation_history(self, n: int = None) -> str:
        """Get formatted conversation history.
        
        Args:
            n: Number of recent turns to retrieve
            
        Returns:
            Formatted history string
        """
        return self.memory.get_conversation_history(n)
    
    def get_conversation_stats(self) -> Dict[str, Any]:
        """Get conversation statistics.
        
        Returns:
            Statistics dictionary
        """
        return self.memory.get_statistics()
    
    def clear_conversation(self) -> None:
        """Clear conversation history."""
        self.memory.clear_history()
    
    def rebuild_vector_store(self) -> bool:
        """Rebuild the vector store from database schema.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.vector_store_manager.initialize_vectorstore(force_rebuild=True)
            return True
        except Exception as e:
            print(f"Error rebuilding vector store: {e}")
            return False


# Global service instance
_service_instance = None


def get_query_service(max_memory_turns: int = 10) -> QueryService:
    """Get or create the global query service instance.
    
    Args:
        max_memory_turns: Maximum conversation turns (only used on first call)
        
    Returns:
        QueryService instance
    """
    global _service_instance
    if _service_instance is None:
        _service_instance = QueryService(max_memory_turns=max_memory_turns)
    return _service_instance


if __name__ == "__main__":
    # Test the query service
    print("=== Testing Query Service ===\n")
    
    service = QueryService()
    
    # Test queries
    test_questions = [
        "Show me the top 5 customers by total spending",
        "What about customers from California?"  # Follow-up question
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{'='*70}")
        print(f"Query {i}: {question}")
        print(f"{'='*70}")
        
        result = service.process_query(question)
        
        if result["error"]:
            print(f"\n❌ Error: {result['error']}")
            continue
        
        print(f"\n✅ Success! (Execution time: {result['execution_time']}s)")
        print(f"Follow-up: {result['is_follow_up']}")
        
        print(f"\n📝 Generated SQL:")
        print(result["sql_query"])
        
        print(f"\n📊 Results: {len(result['results'])} rows")
        if result['results']:
            df = result['results_df']
            print(df.head())
        
        print(f"\n💡 Insights:")
        print(result["insights"][:300] + "...")
        
        print(f"\n🔧 Optimizations:")
        print(result["optimizations"][:200] + "...")
    
    print(f"\n\n{'='*70}")
    print("Conversation Statistics")
    print(f"{'='*70}")
    stats = service.get_conversation_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")
