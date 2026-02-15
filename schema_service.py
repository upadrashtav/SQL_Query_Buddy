"""
Schema Service - Fetches and displays database schema information.
"""
import mysql.connector
from typing import Dict, List
from config import MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE


class SchemaService:
    """Service for fetching and displaying database schema."""
    
    def __init__(self):
        """Initialize schema service."""
        pass
    
    def get_db_connection(self):
        """Get database connection."""
        return mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
    
    def get_tables_and_columns(self) -> Dict[str, List[Dict[str, str]]]:
        """
        Fetch all tables and their columns from the database.
        
        Returns:
            Dictionary mapping table names to list of column info
        """
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            # Get all tables
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_SCHEMA = %s 
                ORDER BY TABLE_NAME
            """, (MYSQL_DATABASE,))
            
            tables = cursor.fetchall()
            schema_info = {}
            
            # For each table, get columns
            for table in tables:
                table_name = table['TABLE_NAME']
                
                cursor.execute("""
                    SELECT 
                        COLUMN_NAME,
                        DATA_TYPE,
                        IS_NULLABLE,
                        COLUMN_KEY
                    FROM INFORMATION_SCHEMA.COLUMNS 
                    WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
                    ORDER BY ORDINAL_POSITION
                """, (MYSQL_DATABASE, table_name))
                
                columns = cursor.fetchall()
                schema_info[table_name] = columns
            
            cursor.close()
            conn.close()
            
            return schema_info
            
        except Exception as e:
            print(f"Error fetching schema: {str(e)}")
            return {}
    
    def format_schema_as_text(self) -> str:
        """
        Format schema information as readable text.
        
        Returns:
            Formatted schema string
        """
        schema_info = self.get_tables_and_columns()
        
        if not schema_info:
            return "Unable to fetch schema information."
        
        output = "📊 DATABASE SCHEMA\n"
        output += "=" * 50 + "\n\n"
        
        for table_name, columns in schema_info.items():
            output += f"📋 TABLE: {table_name}\n"
            output += "-" * 50 + "\n"
            
            for col in columns:
                key_info = ""
                if col['COLUMN_KEY'] == 'PRI':
                    key_info = " 🔑 PRIMARY KEY"
                elif col['COLUMN_KEY'] == 'MUL':
                    key_info = " 🔗 FOREIGN KEY"
                
                nullable = "NULL" if col['IS_NULLABLE'] == 'YES' else "NOT NULL"
                
                output += f"  • {col['COLUMN_NAME']:<30} {col['DATA_TYPE']:<15} {nullable:<10}{key_info}\n"
            
            output += "\n"
        
        return output
