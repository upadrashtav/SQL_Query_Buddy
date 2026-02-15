# Conversation Memory - Store and manage conversation history for context-aware queries
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from collections import deque


class ConversationTurn:
    """Represents a single turn in the conversation."""
    
    def __init__(
        self,
        question: str,
        sql_query: str,
        results_count: int,
        summary: str,
        timestamp: datetime = None
    ):
        self.question = question
        self.sql_query = sql_query
        self.results_count = results_count
        self.summary = summary
        self.timestamp = timestamp or datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "question": self.question,
            "sql_query": self.sql_query,
            "results_count": self.results_count,
            "summary": self.summary,
            "timestamp": self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ConversationTurn':
        """Create from dictionary."""
        return cls(
            question=data["question"],
            sql_query=data["sql_query"],
            results_count=data["results_count"],
            summary=data["summary"],
            timestamp=datetime.fromisoformat(data["timestamp"])
        )
    
    def __repr__(self) -> str:
        return f"ConversationTurn(question='{self.question[:50]}...', results={self.results_count})"


class ConversationMemory:
    """Manages conversation history with configurable memory window."""
    
    def __init__(self, max_turns: int = 10):
        """Initialize conversation memory.
        
        Args:
            max_turns: Maximum number of conversation turns to keep in memory
        """
        self.max_turns = max_turns
        self.turns = deque(maxlen=max_turns)
        self.session_start = datetime.now()
    
    def add_turn(
        self,
        question: str,
        sql_query: str,
        results_count: int,
        summary: str
    ) -> None:
        """Add a new conversation turn.
        
        Args:
            question: User's question
            sql_query: Generated SQL query
            results_count: Number of results returned
            summary: Brief summary of the interaction
        """
        turn = ConversationTurn(
            question=question,
            sql_query=sql_query,
            results_count=results_count,
            summary=summary
        )
        self.turns.append(turn)
    
    def get_recent_turns(self, n: int = None) -> List[ConversationTurn]:
        """Get the N most recent conversation turns.
        
        Args:
            n: Number of turns to retrieve (None for all)
            
        Returns:
            List of conversation turns
        """
        if n is None:
            return list(self.turns)
        return list(self.turns)[-n:]
    
    def get_conversation_history(self, n: int = None) -> str:
        """Get formatted conversation history for LLM context.
        
        Args:
            n: Number of recent turns to include (None for all)
            
        Returns:
            Formatted conversation history string
        """
        turns = self.get_recent_turns(n)
        
        if not turns:
            return "No previous conversation history."
        
        history = "=== Previous Conversation ===\n\n"
        for i, turn in enumerate(turns, 1):
            history += f"Turn {i}:\n"
            history += f"User Question: {turn.question}\n"
            history += f"SQL Query: {turn.sql_query}\n"
            history += f"Results: {turn.results_count} rows\n"
            history += f"Summary: {turn.summary}\n\n"
        
        return history
    
    def get_last_query(self) -> Optional[str]:
        """Get the last SQL query executed.
        
        Returns:
            Last SQL query or None
        """
        if not self.turns:
            return None
        return self.turns[-1].sql_query
    
    def get_last_question(self) -> Optional[str]:
        """Get the last user question.
        
        Returns:
            Last question or None
        """
        if not self.turns:
            return None
        return self.turns[-1].question
    
    def detect_follow_up(self, question: str) -> bool:
        """Detect if the question is a follow-up to previous conversation.
        
        Args:
            question: Current user question
            
        Returns:
            True if this appears to be a follow-up question
        """
        if not self.turns:
            return False
        
        # Keywords that indicate follow-up questions
        follow_up_keywords = [
            "more", "also", "too", "additionally", "different",
            "same", "similar", "other", "another", "show me",
            "what about", "how about", "add", "filter",
            "exclude", "include", "change", "modify",
            "update", "previous", "last", "recent"
        ]
        
        question_lower = question.lower()
        
        # Check for follow-up keywords
        for keyword in follow_up_keywords:
            if keyword in question_lower:
                return True
        
        # Check for very short questions (likely follow-ups)
        if len(question.split()) <= 3:
            return True
        
        return False
    
    def get_context_for_follow_up(self) -> str:
        """Get relevant context for follow-up questions.
        
        Returns:
            Context string for follow-up question handling
        """
        if not self.turns:
            return ""
        
        last_turn = self.turns[-1]
        
        context = f"""
=== Previous Query Context ===
Last Question: {last_turn.question}
Last SQL Query: {last_turn.sql_query}
Last Results: {last_turn.results_count} rows
Summary: {last_turn.summary}

Note: The current question may be a follow-up. Consider modifying the previous query if appropriate.
"""
        return context
    
    def clear_history(self) -> None:
        """Clear all conversation history."""
        self.turns.clear()
        self.session_start = datetime.now()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get conversation statistics.
        
        Returns:
            Dictionary with conversation statistics
        """
        if not self.turns:
            return {
                "total_turns": 0,
                "session_duration": "N/A",
                "avg_results_per_query": 0
            }
        
        duration = datetime.now() - self.session_start
        avg_results = sum(turn.results_count for turn in self.turns) / len(self.turns)
        
        return {
            "total_turns": len(self.turns),
            "session_duration": str(duration).split('.')[0],  # Remove microseconds
            "avg_results_per_query": round(avg_results, 2),
            "session_start": self.session_start.isoformat()
        }
    
    def export_to_json(self) -> str:
        """Export conversation history to JSON.
        
        Returns:
            JSON string of conversation history
        """
        data = {
            "session_start": self.session_start.isoformat(),
            "max_turns": self.max_turns,
            "turns": [turn.to_dict() for turn in self.turns]
        }
        return json.dumps(data, indent=2)
    
    def import_from_json(self, json_str: str) -> None:
        """Import conversation history from JSON.
        
        Args:
            json_str: JSON string of conversation history
        """
        data = json.loads(json_str)
        self.session_start = datetime.fromisoformat(data["session_start"])
        self.max_turns = data["max_turns"]
        self.turns = deque(
            [ConversationTurn.from_dict(turn_data) for turn_data in data["turns"]],
            maxlen=self.max_turns
        )
    
    def __len__(self) -> int:
        """Return number of turns in memory."""
        return len(self.turns)
    
    def __repr__(self) -> str:
        return f"ConversationMemory(turns={len(self.turns)}, max_turns={self.max_turns})"


if __name__ == "__main__":
    # Test the conversation memory
    print("=== Testing Conversation Memory ===")
    
    memory = ConversationMemory(max_turns=5)
    
    # Add some test turns
    memory.add_turn(
        question="Show me top 10 customers by spending",
        sql_query="SELECT * FROM customer ORDER BY total_spent DESC LIMIT 10",
        results_count=10,
        summary="Retrieved top 10 customers by total spending"
    )
    
    memory.add_turn(
        question="What about California customers?",
        sql_query="SELECT * FROM customer WHERE region='CA' ORDER BY total_spent DESC LIMIT 10",
        results_count=5,
        summary="Retrieved top California customers by spending"
    )
    
    print("\n=== Conversation History ===")
    print(memory.get_conversation_history())
    
    print("\n=== Statistics ===")
    stats = memory.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    print("\n=== Follow-up Detection ===")
    test_questions = [
        "Show me the sales data",
        "What about Texas?",
        "Add a filter for date",
        "Give me more details"
    ]
    
    for q in test_questions:
        is_follow_up = memory.detect_follow_up(q)
        print(f"'{q}' -> Follow-up: {is_follow_up}")
    
    print("\n=== Export to JSON ===")
    json_export = memory.export_to_json()
    print(json_export[:200] + "...")
