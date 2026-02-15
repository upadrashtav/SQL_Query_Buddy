"""Quick test for result headers"""
from utils.formatters import format_results_as_html
import pandas as pd

# Test data
df = pd.DataFrame([
    {'customer_id': 1, 'customer_name': 'John Doe', 'total_amount': 1500.50},
    {'customer_id': 2, 'customer_name': 'Jane Smith', 'total_amount': 2300.75},
    {'customer_id': 3, 'customer_name': 'Bob Johnson', 'total_amount': 1750.00}
])

# Test with query
html = format_results_as_html([], df, 'Show me customers with their total amounts')

print("✓ Header Display Test")
print("=" * 60)
print("\nGenerated HTML:\n")
print(html)
print("\n" + "=" * 60)
print("\nChecks:")
print("✓ Has <h3> header:", '<h3' in html)
print("✓ Has record count:", 'records' in html)
print("✓ Has currency formatting:", '$' in html)
