"""
Query History Service - Tracks and manages query history.
"""
from typing import List, Dict, Any
from datetime import datetime
import json


class QueryHistoryService:
    """Service for managing query history."""
    
    def __init__(self, max_history: int = 10):
        """
        Initialize query history service.
        
        Args:
            max_history: Maximum number of queries to keep in history
        """
        self.max_history = max_history
        self.history: List[Dict[str, Any]] = []
    
    def add_query(self, user_question: str, sql_query: str, result_count: int = 0) -> None:
        """
        Add a query to history.
        
        Args:
            user_question: User's natural language question
            sql_query: Generated SQL query
            result_count: Number of results returned
        """
        query_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "question": user_question,
            "sql_query": sql_query,
            "result_count": result_count
        }
        
        # Add to beginning of list
        self.history.insert(0, query_entry)
        
        # Maintain max history size
        if len(self.history) > self.max_history:
            self.history = self.history[:self.max_history]
    
    def get_history(self) -> List[Dict[str, Any]]:
        """
        Get query history.
        
        Returns:
            List of query entries
        """
        return self.history
    
    def get_query_by_index(self, index: int) -> Dict[str, Any]:
        """
        Get a specific query by index.
        
        Args:
            index: Index in history list
            
        Returns:
            Query entry or None if index invalid
        """
        if 0 <= index < len(self.history):
            return self.history[index]
        return None
    
    def clear_history(self) -> None:
        """Clear all query history."""
        self.history = []
    
    def format_history_as_text(self) -> str:
        """
        Format query history as readable text.
        
        Returns:
            Formatted history string
        """
        if not self.history:
            return "No query history yet."
        
        output = "📜 QUERY HISTORY\n"
        output += "=" * 80 + "\n\n"
        
        for i, entry in enumerate(self.history):
            output += f"[{i}] {entry['timestamp']}\n"
            output += f"❓ Question: {entry['question']}\n"
            output += f"📊 Results: {entry['result_count']} records\n"
            output += f"💾 SQL: {entry['sql_query'][:100]}{'...' if len(entry['sql_query']) > 100 else ''}\n"
            output += "-" * 80 + "\n"
        
        return output
