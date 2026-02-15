"""
Application service - Orchestrates business logic for the application.
"""
from typing import Dict, Any, Tuple
import traceback
from query_service import get_query_service
from services.chat_service import ChatService
from query_history_service import QueryHistoryService
from schema_service import SchemaService
from chart_generator import ChartGenerator
from utils.formatters import (
    format_results_as_html,
    format_insights,
    format_explanation,
    format_error_message,
    format_assistant_response,
    format_chat_history
)
from utils.validators import validate_user_input


class ApplicationService:
    """Main application service that orchestrates business logic."""
    
    def __init__(self, max_memory_turns: int = 10):
        """
        Initialize application service.
        
        Args:
            max_memory_turns: Maximum number of conversation turns to remember
        """
        self.query_service = get_query_service(max_memory_turns=max_memory_turns)
        self.chat_service = ChatService()
        self.history_service = QueryHistoryService(max_history=20)
        self.schema_service = SchemaService()
        self.chart_generator = ChartGenerator()
    
    def process_user_query(self, user_question: str) -> Dict[str, Any]:
        """
        Process user's natural language query and return formatted results.
        
        Args:
            user_question: Natural language question from user
            
        Returns:
            Dictionary with formatted outputs for UI display
        """
        # Validate input
        is_valid, error_msg = validate_user_input(user_question)
        if not is_valid:
            return {
                "sql_query": "",
                "results_html": "",
                "insights": "",
                "explanation": "",
                "error_message": format_error_message(error_msg),
                "chat_history": self._get_formatted_chat_history()
            }
        
        # Add user message to chat
        self.chat_service.add_user_message(user_question)
        
        try:
            # Process query through query service
            result = self.query_service.process_query(user_question)
            
            # Check for errors
            if result["error"]:
                error_message = format_error_message(result['error'])
                return {
                    "sql_query": "",
                    "results_html": "",
                    "insights": "",
                    "explanation": "",
                    "error_message": error_message,
                    "chat_history": self._get_formatted_chat_history()
                }
            
            # Format results
            sql_query = result["sql_query"]
            results_html = format_results_as_html(
                result["results"],
                result.get("results_df"),
                user_question,
                sql_query
            )
            insights = format_insights(
                result["insights"],
                result["optimizations"],
                result["execution_time"],
                len(result["results"]),
                result["is_follow_up"]
            )
            explanation = format_explanation(result["explanation"])
            error_message = format_error_message("")
            
            # Add assistant response to chat
            assistant_msg = format_assistant_response(
                sql_query,
                len(result["results"]),
                result["summary"]
            )
            self.chat_service.add_assistant_message(assistant_msg)
            
            # Add to query history
            self.history_service.add_query(
                user_question,
                sql_query,
                len(result["results"])
            )
            
            # Generate chart if applicable
            chart_fig = self.chart_generator.generate_chart(
                result.get("results_df"),
                user_question
            )
            
            return {
                "sql_query": sql_query,
                "results_html": results_html,
                "insights": insights,
                "explanation": explanation,
                "error_message": error_message,
                "chat_history": self._get_formatted_chat_history(),
                "chart": chart_fig
            }
            
        except Exception as e:
            error_details = traceback.format_exc()
            print(f"Error in process_user_query: {error_details}")
            error_message = format_error_message(str(e))
            
            return {
                "sql_query": "",
                "results_html": "",
                "insights": "",
                "explanation": "",
                "error_message": error_message,
                "chat_history": self._get_formatted_chat_history()
            }
    
    def clear_all(self) -> None:
        """Clear all data - chat history and conversation memory."""
        self.chat_service.clear_history()
        self.query_service.clear_conversation()
    
    def get_schema_info(self) -> str:
        """
        Get database schema information.
        
        Returns:
            Formatted schema text
        """
        return self.schema_service.format_schema_as_text()
    
    def get_query_history(self) -> str:
        """
        Get query history.
        
        Returns:
            Formatted history text
        """
        return self.history_service.format_history_as_text()
    
    def rerun_query_by_index(self, index: int) -> Dict[str, Any]:
        """
        Rerun a query from history.
        
        Args:
            index: History index to rerun
            
        Returns:
            Query results dictionary
        """
        query_entry = self.history_service.get_query_by_index(index)
        if not query_entry:
            return {
                "sql_query": "",
                "results_html": "",
                "insights": "",
                "explanation": "",
                "error_message": "Invalid history index",
                "chat_history": self._get_formatted_chat_history(),
                "chart": None
            }
        
        # Rerun the question
        return self.process_user_query(query_entry["question"])
    
    def _get_formatted_chat_history(self) -> str:
        """
        Get formatted chat history with statistics.
        
        Returns:
            Formatted markdown string
        """
        stats = self.query_service.get_conversation_stats()
        history = self.chat_service.get_history()
        return format_chat_history(history, stats)
    
    def get_chat_history(self) -> str:
        """
        Public method to get chat history.
        
        Returns:
            Formatted chat history
        """
        return self._get_formatted_chat_history()
