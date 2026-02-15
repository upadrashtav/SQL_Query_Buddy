"""
Utility functions for input validation.
"""


def validate_user_input(user_question: str) -> tuple[bool, str]:
    """
    Validate user input question.
    
    Args:
        user_question: User's natural language question
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not user_question or not user_question.strip():
        return False, "Please enter a question"
    
    if len(user_question.strip()) < 3:
        return False, "Question is too short. Please provide more details."
    
    return True, ""


def validate_sql_safety(sql_query: str) -> tuple[bool, str]:
    """
    Validate SQL query for dangerous operations.
    
    Args:
        sql_query: SQL query to validate
        
    Returns:
        Tuple of (is_safe, error_message)
    """
    if not sql_query or not sql_query.strip():
        return False, "Empty SQL query"
    
    sql_upper = sql_query.upper().strip()
    
    # List of dangerous operations
    dangerous_operations = [
        'DROP', 'DELETE', 'UPDATE', 'INSERT', 'TRUNCATE', 
        'ALTER', 'CREATE', 'REPLACE', 'GRANT', 'REVOKE'
    ]
    
    # Check for dangerous keywords
    for operation in dangerous_operations:
        if f' {operation} ' in f' {sql_upper} ':
            return False, f"Unsafe operation '{operation}' detected. Only SELECT queries are allowed."
    
    # Ensure query starts with SELECT or WITH (for CTEs)
    if not (sql_upper.startswith('SELECT') or sql_upper.startswith('WITH')):
        return False, "Only SELECT queries are allowed"
    
    return True, ""
