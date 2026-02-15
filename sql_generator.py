# SQL Generator - RAG-based SQL Query Generation Chain
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from vector_store_manager import VectorStoreManager
from config import OPENAI_API_KEY, OPENAI_MODEL


class SQLGenerator:
    """Generates SQL queries using RAG retrieval from vector store."""
    
    def __init__(self, vector_store_manager: VectorStoreManager):
        """Initialize the SQL generator.
        
        Args:
            vector_store_manager: Initialized vector store manager for schema retrieval
        """
        self.vector_store_manager = vector_store_manager
        self.llm = ChatOpenAI(
            openai_api_key=OPENAI_API_KEY,
            model=OPENAI_MODEL,
            temperature=0  # Deterministic for SQL generation
        )
        
        self.sql_prompt = self._create_sql_prompt()
        self.optimization_prompt = self._create_optimization_prompt()
    
    def _create_sql_prompt(self) -> ChatPromptTemplate:
        """Create the SQL generation prompt template."""
        template = """You are an expert MySQL SQL query generator. Generate a syntactically correct MySQL query based on the user's question and the provided database schema context.

=== Database Schema Context ===
{schema_context}

=== User Question ===
{question}

{conversation_history}

=== Instructions ===
1. Analyze the schema context to understand available tables, columns, and relationships
2. Generate a MySQL-compatible SQL query that answers the user's question
3. Use proper JOINs when multiple tables are needed
4. Include appropriate WHERE clauses for filtering
5. Use GROUP BY and aggregate functions when needed
6. Add ORDER BY and LIMIT clauses when appropriate
7. Ensure the query is optimized and follows MySQL best practices
8. IMPORTANT: Return ONLY the SQL query without any explanation, comments, or markdown formatting
9. Do NOT use markdown code blocks or backticks

=== SQL Query ==="""
        
        return ChatPromptTemplate.from_template(template)
    
    def _create_optimization_prompt(self) -> ChatPromptTemplate:
        """Create the query optimization prompt template."""
        template = """You are a database optimization expert. Analyze the SQL query and provide optimization suggestions.

=== SQL Query ===
{sql_query}

=== Schema Context ===
{schema_context}

=== Instructions ===
Provide 2-3 specific optimization suggestions for this query, such as:
- Index recommendations
- Query rewrite suggestions
- Performance considerations
- Best practices

Keep suggestions concise and actionable.

=== Optimization Suggestions ==="""
        
        return ChatPromptTemplate.from_template(template)
    
    def _retrieve_schema_context(self, question: str, k: int = 4) -> str:
        """Retrieve relevant schema context using RAG.
        
        Args:
            question: User's question
            k: Number of documents to retrieve
            
        Returns:
            Formatted schema context string
        """
        return self.vector_store_manager.get_relevant_context(question, k=k)
    
    def _extract_tables_from_query(self, sql_query: str) -> List[str]:
        """Extract table names from SQL query.
        
        Args:
            sql_query: SQL query string
            
        Returns:
            List of table names used in the query
        """
        import re
        
        # Simple regex to find table names after FROM and JOIN
        pattern = r'(?:FROM|JOIN)\s+(\w+)'
        matches = re.findall(pattern, sql_query, re.IGNORECASE)
        
        # Remove duplicates and return
        return list(set(matches))
    
    def _clean_sql_output(self, sql_query: str) -> str:
        """Clean the SQL query output from LLM.
        
        Args:
            sql_query: Raw SQL query from LLM
            
        Returns:
            Cleaned SQL query
        """
        # Remove markdown code blocks
        sql_query = sql_query.replace("```sql", "").replace("```", "")
        
        # Remove leading/trailing whitespace
        sql_query = sql_query.strip()
        
        # Remove any explanatory text before or after the query
        lines = sql_query.split('\n')
        cleaned_lines = []
        in_query = False
        
        for line in lines:
            line_upper = line.strip().upper()
            # Start capturing when we see SQL keywords
            if any(keyword in line_upper for keyword in ['SELECT', 'WITH', 'INSERT', 'UPDATE', 'DELETE']):
                in_query = True
            
            if in_query:
                cleaned_lines.append(line)
                
            # Stop capturing after semicolon (end of query)
            if ';' in line and in_query:
                break
        
        cleaned_query = '\n'.join(cleaned_lines).strip()
        
        # Ensure query ends with semicolon
        if cleaned_query and not cleaned_query.endswith(';'):
            cleaned_query += ';'
        
        return cleaned_query
    
    def generate_sql(
        self,
        question: str,
        conversation_history: str = ""
    ) -> Dict[str, Any]:
        """Generate SQL query for the user's question using RAG.
        
        Args:
            question: User's natural language question
            conversation_history: Previous conversation context
            
        Returns:
            Dictionary containing SQL query and metadata
        """
        result = {
            "sql_query": "",
            "schema_context": "",
            "optimizations": "",
            "tables_used": [],
            "error": None
        }
        
        try:
            # Step 1: Retrieve relevant schema context using RAG
            schema_context = self._retrieve_schema_context(question)
            result["schema_context"] = schema_context
            
            # Step 2: Format conversation history
            history_text = ""
            if conversation_history:
                history_text = f"\n=== Previous Conversation ===\n{conversation_history}\n"
            
            # Step 3: Create SQL generation chain
            sql_chain = (
                self.sql_prompt
                | self.llm
                | StrOutputParser()
            )
            
            # Step 4: Generate SQL query
            raw_sql = sql_chain.invoke({
                "question": question,
                "schema_context": schema_context,
                "conversation_history": history_text
            })
            
            # Step 5: Clean the SQL output
            cleaned_sql = self._clean_sql_output(raw_sql)
            result["sql_query"] = cleaned_sql
            
            # Step 6: Extract tables used
            result["tables_used"] = self._extract_tables_from_query(cleaned_sql)
            
            # Step 7: Generate optimization suggestions
            optimization_chain = (
                self.optimization_prompt
                | self.llm
                | StrOutputParser()
            )
            
            optimizations = optimization_chain.invoke({
                "sql_query": cleaned_sql,
                "schema_context": schema_context
            })
            
            result["optimizations"] = optimizations.strip()
            
        except Exception as e:
            result["error"] = f"Error generating SQL: {str(e)}"
            import traceback
            print(f"SQL Generation Error: {traceback.format_exc()}")
        
        return result
    
    def generate_sql_with_validation(
        self,
        question: str,
        conversation_history: str = "",
        max_retries: int = 2
    ) -> Dict[str, Any]:
        """Generate SQL query with validation and retry logic.
        
        Args:
            question: User's natural language question
            conversation_history: Previous conversation context
            max_retries: Maximum number of retry attempts
            
        Returns:
            Dictionary containing SQL query and metadata
        """
        for attempt in range(max_retries + 1):
            result = self.generate_sql(question, conversation_history)
            
            if result["error"]:
                return result
            
            # Basic validation: check if query starts with SELECT
            sql_upper = result["sql_query"].strip().upper()
            if sql_upper.startswith('SELECT') or sql_upper.startswith('WITH'):
                return result
            
            # If validation fails and we have retries left, try again
            if attempt < max_retries:
                print(f"SQL validation failed (attempt {attempt + 1}), retrying...")
                continue
            else:
                result["error"] = "Generated SQL failed validation after maximum retries"
                return result
        
        return result


if __name__ == "__main__":
    # Test the SQL generator
    print("=== Initializing SQL Generator ===")
    
    from vector_store_manager import VectorStoreManager
    
    # Initialize vector store
    vector_store = VectorStoreManager()
    vector_store.initialize_vectorstore()
    
    # Initialize SQL generator
    generator = SQLGenerator(vector_store)
    
    print("\n=== Testing SQL Generation ===")
    
    test_questions = [
        "Show me the top 10 customers by total spending",
        "What are the most popular products in the Electronics category?",
        "Find customers who haven't ordered in the last 90 days"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{'='*70}")
        print(f"Test {i}: {question}")
        print(f"{'='*70}")
        
        result = generator.generate_sql(question)
        
        if result["error"]:
            print(f"\n❌ Error: {result['error']}")
            continue
        
        print(f"\n✅ SQL Generated Successfully")
        print(f"\nTables Used: {', '.join(result['tables_used'])}")
        
        print(f"\n📝 Generated SQL Query:")
        print(result["sql_query"])
        
        print(f"\n🔧 Optimization Suggestions:")
        print(result["optimizations"][:300] + "...")
        
        print(f"\n📚 Schema Context Retrieved:")
        print(f"(Retrieved {len(result['schema_context'])} characters of context)")
