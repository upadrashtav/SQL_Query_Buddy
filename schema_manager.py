# Schema Manager - Extract DDL, Column Descriptions, and Example Queries
from typing import List, Dict
import mysql.connector
from config import MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE


class SchemaManager:
    """Manages database schema extraction and documentation."""
    
    def __init__(self):
        self.database = MYSQL_DATABASE
        
    def get_connection(self):
        """Create and return a MySQL database connection."""
        return mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
    
    def get_all_tables(self) -> List[str]:
        """Get list of all tables in the database."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(f"SHOW TABLES FROM {self.database}")
        tables = [table[0] for table in cursor.fetchall()]
        
        cursor.close()
        conn.close()
        
        return tables
    
    def get_table_ddl(self, table_name: str) -> str:
        """Get CREATE TABLE statement for a table."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(f"SHOW CREATE TABLE {table_name}")
        result = cursor.fetchone()
        ddl = result[1] if result else ""
        
        cursor.close()
        conn.close()
        
        return ddl
    
    def get_table_columns(self, table_name: str) -> List[Dict[str, str]]:
        """Get detailed column information for a table."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = f"""
        SELECT 
            COLUMN_NAME,
            DATA_TYPE,
            IS_NULLABLE,
            COLUMN_KEY,
            COLUMN_DEFAULT,
            EXTRA,
            COLUMN_COMMENT
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = '{self.database}' AND TABLE_NAME = '{table_name}'
        ORDER BY ORDINAL_POSITION
        """
        
        cursor.execute(query)
        columns = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return columns
    
    def get_table_relationships(self, table_name: str) -> List[Dict[str, str]]:
        """Get foreign key relationships for a table."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = f"""
        SELECT 
            COLUMN_NAME,
            REFERENCED_TABLE_NAME,
            REFERENCED_COLUMN_NAME,
            CONSTRAINT_NAME
        FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = '{self.database}' 
        AND TABLE_NAME = '{table_name}'
        AND REFERENCED_TABLE_NAME IS NOT NULL
        """
        
        cursor.execute(query)
        relationships = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return relationships
    
    def get_table_indexes(self, table_name: str) -> List[Dict[str, str]]:
        """Get index information for a table."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = f"""
        SELECT 
            INDEX_NAME,
            COLUMN_NAME,
            NON_UNIQUE,
            INDEX_TYPE
        FROM INFORMATION_SCHEMA.STATISTICS
        WHERE TABLE_SCHEMA = '{self.database}' AND TABLE_NAME = '{table_name}'
        ORDER BY INDEX_NAME, SEQ_IN_INDEX
        """
        
        cursor.execute(query)
        indexes = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return indexes
    
    def generate_table_description(self, table_name: str) -> str:
        """Generate a comprehensive description of a table."""
        columns = self.get_table_columns(table_name)
        relationships = self.get_table_relationships(table_name)
        
        description = f"Table: {table_name}\n\n"
        description += "Columns:\n"
        
        for col in columns:
            col_desc = f"  - {col['COLUMN_NAME']} ({col['DATA_TYPE']})"
            if col['COLUMN_KEY'] == 'PRI':
                col_desc += " [PRIMARY KEY]"
            elif col['COLUMN_KEY'] == 'UNI':
                col_desc += " [UNIQUE]"
            if col['IS_NULLABLE'] == 'NO':
                col_desc += " NOT NULL"
            if col['EXTRA']:
                col_desc += f" {col['EXTRA']}"
            if col['COLUMN_COMMENT']:
                col_desc += f" - {col['COLUMN_COMMENT']}"
            description += col_desc + "\n"
        
        if relationships:
            description += "\nRelationships:\n"
            for rel in relationships:
                description += f"  - {rel['COLUMN_NAME']} -> {rel['REFERENCED_TABLE_NAME']}.{rel['REFERENCED_COLUMN_NAME']}\n"
        
        return description
    
    def get_example_queries(self) -> List[Dict[str, str]]:
        """Get example queries for the retail_db database."""
        examples = [
            {
                "description": "Get top 10 customers by total order amount",
                "sql": """SELECT c.customer_id, c.name, c.email, SUM(o.amount) as total_spent
FROM customer c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name, c.email
ORDER BY total_spent DESC
LIMIT 10;""",
                "tables": "customer, orders"
            },
            {
                "description": "Find most popular products by quantity sold",
                "sql": """SELECT p.product_id, p.name, p.category, SUM(oi.quantity) as total_sold
FROM product p
JOIN order_items oi ON p.product_id = oi.product_id
GROUP BY p.product_id, p.name, p.category
ORDER BY total_sold DESC
LIMIT 10;""",
                "tables": "product, order_items"
            },
            {
                "description": "Get monthly sales trend",
                "sql": """SELECT 
    DATE_FORMAT(order_date, '%Y-%m') as month,
    COUNT(*) as order_count,
    SUM(amount) as total_revenue
FROM orders
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY month DESC;""",
                "tables": "orders"
            },
            {
                "description": "Find customers who haven't ordered in the last 90 days",
                "sql": """SELECT c.customer_id, c.name, c.email, MAX(o.order_date) as last_order_date
FROM customer c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name, c.email
HAVING last_order_date < DATE_SUB(CURDATE(), INTERVAL 90 DAY) OR last_order_date IS NULL;""",
                "tables": "customer, orders"
            },
            {
                "description": "Get product category performance",
                "sql": """SELECT 
    p.category,
    COUNT(DISTINCT p.product_id) as product_count,
    SUM(oi.quantity) as total_units_sold,
    SUM(oi.quantity * p.price) as total_revenue
FROM product p
LEFT JOIN order_items oi ON p.product_id = oi.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;""",
                "tables": "product, order_items"
            },
            {
                "description": "Find average order value by customer region",
                "sql": """SELECT 
    c.region,
    COUNT(DISTINCT c.customer_id) as customer_count,
    COUNT(o.order_id) as order_count,
    AVG(o.amount) as avg_order_value
FROM customer c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.region
ORDER BY avg_order_value DESC;""",
                "tables": "customer, orders"
            },
            {
                "description": "Get order details with products",
                "sql": """SELECT 
    o.order_id,
    o.order_date,
    c.name as customer_name,
    p.name as product_name,
    oi.quantity,
    p.price,
    (oi.quantity * p.price) as line_total
FROM orders o
JOIN customer c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN product p ON oi.product_id = p.product_id
ORDER BY o.order_date DESC;""",
                "tables": "customer, orders, order_items, product"
            },
            {
                "description": "Find customers with multiple orders",
                "sql": """SELECT 
    c.customer_id,
    c.name,
    c.email,
    COUNT(o.order_id) as order_count,
    SUM(o.amount) as total_spent
FROM customer c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name, c.email
HAVING order_count > 1
ORDER BY order_count DESC;""",
                "tables": "customer, orders"
            },
            {
                "description": "Get new customer signups by month",
                "sql": """SELECT 
    DATE_FORMAT(signup_date, '%Y-%m') as signup_month,
    COUNT(*) as new_customers
FROM customer
GROUP BY DATE_FORMAT(signup_date, '%Y-%m')
ORDER BY signup_month DESC;""",
                "tables": "customer"
            },
            {
                "description": "Find products never ordered",
                "sql": """SELECT p.product_id, p.name, p.category, p.price
FROM product p
LEFT JOIN order_items oi ON p.product_id = oi.product_id
WHERE oi.product_id IS NULL;""",
                "tables": "product, order_items"
            }
        ]
        
        return examples
    
    def get_all_schema_info(self) -> Dict[str, any]:
        """Get comprehensive schema information for all tables."""
        tables = self.get_all_tables()
        schema_info = {
            "database": self.database,
            "tables": {}
        }
        
        for table in tables:
            schema_info["tables"][table] = {
                "ddl": self.get_table_ddl(table),
                "columns": self.get_table_columns(table),
                "relationships": self.get_table_relationships(table),
                "indexes": self.get_table_indexes(table),
                "description": self.generate_table_description(table)
            }
        
        schema_info["example_queries"] = self.get_example_queries()
        
        return schema_info


if __name__ == "__main__":
    # Test the schema manager
    manager = SchemaManager()
    
    print("=== All Tables ===")
    tables = manager.get_all_tables()
    for table in tables:
        print(f"  - {table}")
    
    print("\n=== Sample Table Description (customer) ===")
    print(manager.generate_table_description("customer"))
    
    print("\n=== Example Queries ===")
    examples = manager.get_example_queries()
    for i, ex in enumerate(examples[:3], 1):
        print(f"\n{i}. {ex['description']}")
        print(f"   Tables: {ex['tables']}")
