# Insight Generator - LLM Chain for Generating Narrative Insights from SQL Results
from typing import List, Dict, Any
import pandas as pd
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import OPENAI_API_KEY, OPENAI_MODEL


class InsightGenerator:
    """Generates narrative insights and explanations from SQL queries and results."""
    
    def __init__(self):
        """Initialize the insight generator."""
        self.llm = ChatOpenAI(
            openai_api_key=OPENAI_API_KEY,
            model=OPENAI_MODEL,
            temperature=0.3  # Slightly higher for more creative insights
        )
        
        self.insight_prompt = self._create_insight_prompt()
        self.explanation_prompt = self._create_explanation_prompt()
        self.summary_prompt = self._create_summary_prompt()
    
    def _create_insight_prompt(self) -> ChatPromptTemplate:
        """Create the insight generation prompt template."""
        template = """You are a data analyst expert. Analyze the SQL query results and provide meaningful business insights.

=== User Question ===
{question}

=== SQL Query ===
{sql_query}

=== Query Results ===
{results_summary}

=== Full Results (first {row_count} rows) ===
{results_data}

=== Instructions ===
Analyze the results and provide:
1. **Key Findings**: 2-3 most important insights from the data
2. **Trends & Patterns**: Any notable trends, patterns, or anomalies
3. **Business Impact**: What these findings mean for business decisions
4. **Recommendations**: 1-2 actionable recommendations based on the data

Be specific, use numbers from the results, and make insights actionable.

=== Insights ==="""
        
        return ChatPromptTemplate.from_template(template)
    
    def _create_explanation_prompt(self) -> ChatPromptTemplate:
        """Create the SQL explanation prompt template."""
        template = """You are a SQL educator. Explain the SQL query in a clear, educational manner.

=== User Question ===
{question}

=== SQL Query ===
{sql_query}

=== Instructions ===
Provide a clear explanation that includes:
1. **Query Purpose**: What the query is designed to find
2. **Tables Used**: Which tables are accessed and why
3. **Key Operations**: Important SQL operations (JOINs, WHERE, GROUP BY, etc.)
4. **Result Structure**: What columns are in the output and what they represent

Use simple language that someone with basic SQL knowledge can understand.

=== Explanation ==="""
        
        return ChatPromptTemplate.from_template(template)
    
    def _create_summary_prompt(self) -> ChatPromptTemplate:
        """Create the summary prompt template for conversation memory."""
        template = """Create a concise summary of this database query interaction.

=== User Question ===
{question}

=== SQL Query ===
{sql_query}

=== Results Summary ===
{results_summary}

=== Instructions ===
Create a brief 1-2 sentence summary that captures:
- What the user asked
- What data was retrieved
- Key finding (if any)

Summary:"""
        
        return ChatPromptTemplate.from_template(template)
    
    def _format_results_for_llm(
        self, 
        results: List[Dict[str, Any]], 
        max_rows: int = 10
    ) -> tuple:
        """Format query results for LLM consumption.
        
        Args:
            results: Query results as list of dictionaries
            max_rows: Maximum rows to include in detailed view
            
        Returns:
            Tuple of (results_summary, results_data)
        """
        if not results:
            return "No results returned", "No data"
        
        df = pd.DataFrame(results)
        
        # Results summary
        summary = f"""
Total Rows: {len(df)}
Columns: {', '.join(df.columns.tolist())}
"""
        
        # Add numeric column statistics if available
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            summary += "\nNumeric Column Statistics:\n"
            for col in numeric_cols[:3]:  # Limit to first 3 numeric columns
                summary += f"  - {col}: min={df[col].min()}, max={df[col].max()}, avg={df[col].mean():.2f}\n"
        
        # Format sample data
        sample_df = df.head(max_rows)
        results_data = sample_df.to_string(index=False)
        
        return summary, results_data
    
    def generate_insights(
        self,
        question: str,
        sql_query: str,
        results: List[Dict[str, Any]]
    ) -> str:
        """Generate insights from SQL query results.
        
        Args:
            question: Original user question
            sql_query: SQL query that was executed
            results: Query results
            
        Returns:
            Narrative insights in markdown format
        """
        results_summary, results_data = self._format_results_for_llm(results)
        
        insight_chain = (
            self.insight_prompt
            | self.llm
            | StrOutputParser()
        )
        
        insights = insight_chain.invoke({
            "question": question,
            "sql_query": sql_query,
            "results_summary": results_summary,
            "results_data": results_data,
            "row_count": min(len(results), 10)
        })
        
        return insights.strip()
    
    def explain_query(
        self,
        question: str,
        sql_query: str
    ) -> str:
        """Generate explanation of SQL query.
        
        Args:
            question: Original user question
            sql_query: SQL query to explain
            
        Returns:
            Explanation in markdown format
        """
        explanation_chain = (
            self.explanation_prompt
            | self.llm
            | StrOutputParser()
        )
        
        explanation = explanation_chain.invoke({
            "question": question,
            "sql_query": sql_query
        })
        
        return explanation.strip()
    
    def generate_summary(
        self,
        question: str,
        sql_query: str,
        results: List[Dict[str, Any]]
    ) -> str:
        """Generate concise summary for conversation memory.
        
        Args:
            question: Original user question
            sql_query: SQL query that was executed
            results: Query results
            
        Returns:
            Brief summary string
        """
        results_summary, _ = self._format_results_for_llm(results)
        
        summary_chain = (
            self.summary_prompt
            | self.llm
            | StrOutputParser()
        )
        
        summary = summary_chain.invoke({
            "question": question,
            "sql_query": sql_query,
            "results_summary": results_summary
        })
        
        return summary.strip()
    
    def generate_visualization_suggestions(
        self,
        question: str,
        sql_query: str,
        results: List[Dict[str, Any]]
    ) -> str:
        """Suggest appropriate visualizations for the data.
        
        Args:
            question: Original user question
            sql_query: SQL query
            results: Query results
            
        Returns:
            Visualization suggestions
        """
        if not results:
            return "No visualizations suggested (no data)"
        
        df = pd.DataFrame(results)
        
        viz_template = """Based on the query results, suggest appropriate data visualizations.

=== Query Results Structure ===
Columns: {columns}
Row Count: {row_count}
Numeric Columns: {numeric_cols}
Text Columns: {text_cols}

=== User Question ===
{question}

=== Instructions ===
Suggest 1-2 most appropriate visualization types (bar chart, line chart, pie chart, scatter plot, table, etc.) and explain why they would be effective for this data.

Suggestions:"""
        
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        text_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        viz_prompt = ChatPromptTemplate.from_template(viz_template)
        viz_chain = viz_prompt | self.llm | StrOutputParser()
        
        suggestions = viz_chain.invoke({
            "columns": ', '.join(df.columns.tolist()),
            "row_count": len(df),
            "numeric_cols": ', '.join(numeric_cols) if numeric_cols else "None",
            "text_cols": ', '.join(text_cols) if text_cols else "None",
            "question": question
        })
        
        return suggestions.strip()


if __name__ == "__main__":
    # Test the insight generator
    print("=== Initializing Insight Generator ===")
    generator = InsightGenerator()
    
    # Mock data for testing
    test_question = "Show me the top 5 customers by total spending"
    test_sql = """SELECT 
        c.customer_id,
        c.name,
        c.email,
        SUM(o.amount) as total_spent
    FROM customer c
    JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.name, c.email
    ORDER BY total_spent DESC
    LIMIT 5;"""
    
    test_results = [
        {"customer_id": 1, "name": "John Doe", "email": "john@example.com", "total_spent": 5420.50},
        {"customer_id": 2, "name": "Jane Smith", "email": "jane@example.com", "total_spent": 4890.25},
        {"customer_id": 3, "name": "Bob Johnson", "email": "bob@example.com", "total_spent": 4150.00},
        {"customer_id": 4, "name": "Alice Williams", "email": "alice@example.com", "total_spent": 3890.75},
        {"customer_id": 5, "name": "Charlie Brown", "email": "charlie@example.com", "total_spent": 3650.00}
    ]
    
    print("\n=== Testing Insights Generation ===")
    insights = generator.generate_insights(test_question, test_sql, test_results)
    print(insights)
    
    print("\n=== Testing Query Explanation ===")
    explanation = generator.explain_query(test_question, test_sql)
    print(explanation)
    
    print("\n=== Testing Summary Generation ===")
    summary = generator.generate_summary(test_question, test_sql, test_results)
    print(f"Summary: {summary}")
