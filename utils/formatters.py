"""
Utility functions for formatting data for display.
"""
import pandas as pd
from typing import Dict, List, Any


def _generate_result_header(query: str = None, result_count: int = 0) -> str:
    """
    Generate a descriptive header for query results.
    
    Args:
        query: User's query
        result_count: Number of results
        
    Returns:
        HTML formatted header string
    """
    if query:
        # Clean up query for display
        query_display = query.strip().rstrip('?').strip()
        header_text = f"Query Results: {query_display}"
    else:
        header_text = "Query Results"
    
    count_text = f"({result_count} {'record' if result_count == 1 else 'records'})"
    
    return f'<h3 style="margin-bottom: 10px; color: #2c3e50;">{header_text} <span style="font-size: 0.85em; color: #7f8c8d;">{count_text}</span></h3>'


def _format_currency_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Format currency columns in DataFrame.
    
    Args:
        df: DataFrame to format
        
    Returns:
        DataFrame with formatted currency columns
    """
    # Common currency column name patterns (expanded)
    currency_patterns = [
        'price', 'cost', 'amount', 'total', 'revenue', 'sales', 
        'salary', 'wage', 'payment', 'balance', 'spent', 'value',
        'paid', 'fee', 'charge', 'income', 'profit', 'loss',
        'sum', 'subtotal', 'grand_total', 'net', 'gross'
    ]
    
    # Patterns that should NOT be formatted as currency (counts, IDs, quantities)
    non_currency_patterns = ['count', 'cnt', 'num', 'number', 'qty', 'quantity', 'id']
    
    # Create a copy to avoid modifying original
    df_formatted = df.copy()
    
    for col in df_formatted.columns:
        col_lower = str(col).lower().replace('_', ' ')
        
        # Skip if column name suggests it's a count, ID, or quantity
        if any(pattern in col_lower for pattern in non_currency_patterns):
            continue
            
        # Check if column name contains any currency pattern
        if any(pattern in col_lower for pattern in currency_patterns):
            try:
                # Try to convert to numeric if not already
                if not pd.api.types.is_numeric_dtype(df_formatted[col]):
                    df_formatted[col] = pd.to_numeric(df_formatted[col], errors='coerce')
                
                # Format as currency with $ symbol, commas, and 2 decimal places
                df_formatted[col] = df_formatted[col].apply(
                    lambda x: f"${x:,.2f}" if pd.notna(x) else ""
                )
            except (ValueError, TypeError):
                # If conversion fails, leave column as is
                pass
    
    return df_formatted


def format_results_as_html(results: List[Dict], results_df: pd.DataFrame = None, query: str = None, sql_query: str = None) -> str:
    """
    Convert query results to HTML table with currency formatting and descriptive header.
    
    Args:
        results: List of result dictionaries
        results_df: Optional pandas DataFrame
        query: Optional user query for generating header
        sql_query: Optional SQL query used to generate results
        
    Returns:
        HTML formatted table string with header
    """
    # Use provided DataFrame or create one from results
    if results_df is not None:
        df = results_df.copy()
    elif results:
        df = pd.DataFrame(results)
    else:
        return "<p>No results found.</p>"
    
    # Intelligently determine whether to apply currency formatting based on SQL query
    skip_currency_format = False
    if sql_query:
        sql_upper = sql_query.upper()
        # Skip currency formatting only if COUNT is used WITHOUT SUM/AVG
        has_count = 'COUNT(' in sql_upper
        has_sum_or_avg = 'SUM(' in sql_upper or 'AVG(' in sql_upper
        
        # Only skip formatting if it's a COUNT query without monetary aggregates
        if has_count and not has_sum_or_avg:
            skip_currency_format = True
    
    # Apply currency formatting based on query type
    if skip_currency_format:
        df_formatted = df
    else:
        df_formatted = _format_currency_columns(df)
    
    # Generate descriptive header
    header = _generate_result_header(query, len(df))
    
    # Combine header and table
    table_html = df_formatted.to_html(index=False, classes="table table-striped", escape=False)
    return f"{header}\n{table_html}"


def format_insights(insights: str, optimizations: str, execution_time: float, 
                    result_count: int, is_follow_up: bool) -> str:
    """
    Format AI insights for display.
    
    Args:
        insights: AI-generated insights text
        optimizations: Optimization suggestions
        execution_time: Query execution time in seconds
        result_count: Number of results returned
        is_follow_up: Whether this was a follow-up query
        
    Returns:
        Formatted markdown string
    """
    return f"""
### 💡 AI Insights:
{insights}

---
### 🔧 Optimization Suggestions:
{optimizations}

---
**Execution Time:** {execution_time}s | **Rows:** {result_count} | **Follow-up:** {'Yes' if is_follow_up else 'No'}
"""


def format_explanation(explanation: str) -> str:
    """
    Format query explanation for display.
    
    Args:
        explanation: Query explanation text
        
    Returns:
        Formatted markdown string
    """
    return f"""
### 📖 Query Explanation:
{explanation}
"""


def format_chat_history(chat_history: List[Dict[str, str]], stats: Dict[str, Any]) -> str:
    """
    Format chat history for display.
    
    Args:
        chat_history: List of chat messages with role and content
        stats: Session statistics dictionary
        
    Returns:
        Formatted markdown string
    """
    stats_section = f"""
### 📊 Session Statistics:
- **Total Queries:** {stats.get('total_turns', 0)}
- **Session Duration:** {stats.get('session_duration', '0m 0s')}
- **Avg Results/Query:** {stats.get('avg_results_per_query', 0)}

---
"""
    
    if not chat_history:
        return stats_section + "No chat history yet."
    
    history_section = "### 📜 Chat History:\n\n"
    for i, msg in enumerate(chat_history):
        role = "🧑 User" if msg["role"] == "user" else "🤖 Assistant"
        history_section += f"**{i+1}. {role}:** {msg['content']}\n\n"
    
    return stats_section + history_section


def format_error_message(error: str) -> str:
    """
    Format error message for display.
    
    Args:
        error: Error message
        
    Returns:
        Formatted error message
    """
    if error:
        return f"❌ Error: {error}"
    return "✅ Query executed successfully!"


def format_assistant_response(sql_query: str, result_count: int, summary: str) -> str:
    """
    Format assistant response for chat history.
    
    Args:
        sql_query: Generated SQL query
        result_count: Number of results
        summary: Query summary
        
    Returns:
        Formatted response string
    """
    return f"SQL: {sql_query}\nResults: {result_count} records found\nSummary: {summary}"
