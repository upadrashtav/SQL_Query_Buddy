"""
Chat service - Manages chat history and interactions.
"""
from typing import List, Dict, Any


class ChatService:
    """Manages chat history and user interactions."""
    
    def __init__(self):
        """Initialize chat service."""
        self.chat_history: List[Dict[str, str]] = []
    
    def add_user_message(self, content: str) -> None:
        """
        Add user message to chat history.
        
        Args:
            content: User's message content
        """
        self.chat_history.append({
            "role": "user",
            "content": content
        })
    
    def add_assistant_message(self, content: str) -> None:
        """
        Add assistant message to chat history.
        
        Args:
            content: Assistant's message content
        """
        self.chat_history.append({
            "role": "assistant",
            "content": content
        })
    
    def get_history(self) -> List[Dict[str, str]]:
        """
        Get chat history.
        
        Returns:
            List of chat messages
        """
        return self.chat_history
    
    def clear_history(self) -> None:
        """Clear all chat history."""
        self.chat_history = []
    
    def get_message_count(self) -> int:
        """
        Get total number of messages.
        
        Returns:
            Number of messages in history
        """
        return len(self.chat_history)
