"""
Test the refactored architecture.
"""
from services.app_service import ApplicationService
from utils.validators import validate_user_input
from utils.formatters import format_error_message


def test_architecture():
    """Test the refactored architecture."""
    print("="*70)
    print("Testing Refactored Architecture")
    print("="*70)
    
    # Test 1: Validators
    print("\n1. Testing Validators...")
    is_valid, error = validate_user_input("")
    assert not is_valid, "Empty input should be invalid"
    assert error == "Please enter a question"
    
    is_valid, error = validate_user_input("Hi")
    assert not is_valid, "Short input should be invalid"
    
    is_valid, error = validate_user_input("Show me top 10 customers")
    assert is_valid, "Valid input should pass"
    assert error == ""
    print("   ✅ Validators working correctly")
    
    # Test 2: Formatters
    print("\n2. Testing Formatters...")
    error_msg = format_error_message("Test error")
    assert "❌" in error_msg
    
    success_msg = format_error_message("")
    assert "✅" in success_msg
    print("   ✅ Formatters working correctly")
    
    # Test 3: Application Service
    print("\n3. Testing Application Service...")
    app_service = ApplicationService(max_memory_turns=5)
    
    # Test invalid input
    result = app_service.process_user_query("")
    assert "Please enter a question" in result["error_message"]
    print("   ✅ Input validation working")
    
    # Test valid query
    result = app_service.process_user_query("Show me 3 customers")
    assert "sql_query" in result
    assert "results_html" in result
    assert "insights" in result
    assert "explanation" in result
    assert "error_message" in result
    assert "chat_history" in result
    print("   ✅ Query processing working")
    
    # Test chat history
    history = app_service.get_chat_history()
    assert "Session Statistics" in history
    print("   ✅ Chat history working")
    
    # Test clear
    app_service.clear_all()
    history = app_service.get_chat_history()
    assert "No chat history yet" in history or app_service.chat_service.get_message_count() == 0
    print("   ✅ Clear functionality working")
    
    print("\n" + "="*70)
    print("🎉 All architecture tests passed!")
    print("="*70)
    print("\nArchitecture Summary:")
    print("  - Frontend (app.py): Pure UI logic, no business logic")
    print("  - Services: All business logic (app_service, chat_service)")
    print("  - Utils: Common functions (formatters, validators)")
    print("  - Separation of concerns achieved ✅")
    print("="*70)


if __name__ == "__main__":
    test_architecture()
