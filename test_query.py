"""Test the specific query that was causing the error"""
from services.app_service import ApplicationService

app = ApplicationService()
result = app.process_user_query('show top 10 customers by sales for region FL. return customer details and total amount sold')

print("✓ Query Test Results")
print("=" * 60)
print(f"Error message: {result['error_message']}")
print(f"SQL Query generated: {len(result['sql_query'])} characters")
print(f"Has results HTML: {len(result['results_html'])} characters")
print(f"Has header: {'<h3' in result['results_html']}")
print("\nFirst 500 chars of results HTML:")
print(result['results_html'][:500])
