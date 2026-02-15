# SQL Query Buddy - Enhanced with RAG and LLM

An intelligent SQL query assistant that converts natural language questions into SQL queries, executes them against a MySQL database, and provides AI-powered insights.

## 🎯 Features

### 1. **RAG-Based Schema Retrieval** 📚
- Uses ChromaDB vector store for semantic search of database schema
- Stores table DDL, column descriptions, and example queries
- Retrieves relevant schema context for accurate SQL generation

### 2. **LLM-Powered SQL Generation** 🤖
- Generates syntactically correct MySQL queries from natural language
- Uses retrieved schema context via RAG for accuracy
- Provides optimization suggestions for generated queries
- Validates query syntax before execution

### 3. **Intelligent Insight Generation** 💡
- Analyzes query results to provide business insights
- Identifies trends, patterns, and anomalies
- Offers actionable recommendations
- Explains queries in simple, non-technical language

### 4. **Conversational Memory** 🧠
- Stores last 10 conversation turns (configurable)
- Tracks: question, SQL query, results count, and summary
- Enables follow-up questions like "What about California?", "Add filter for date range"
- Automatically detects context from previous queries

## 📁 Project Structure

```
SQL_Query_Buddy/
├── app.py                      # Gradio frontend interface
├── config.py                   # Configuration and environment variables
├── dbscripts.py               # Database creation scripts
├── initialize.py              # Initialization script (run first!)
│
├── schema_manager.py          # Extract DDL, columns, relationships
├── vector_store_manager.py    # ChromaDB RAG retriever
├── sql_generator.py           # LLM-based SQL generation
├── insight_generator.py       # AI-powered insight generation
├── conversation_memory.py     # Conversation history management
├── query_service.py           # Orchestration service
│
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (API keys, DB credentials)
└── data/
    └── vector_store/          # ChromaDB persistent storage
```

## 🚀 Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Ensure your `.env` file contains:

```env
# OpenAI API Key
OPENAI_API_KEY=your_openai_api_key

# MySQL Database Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DB=retail_db
```

### 3. Create Database and Tables

```bash
python dbscripts.py
```

This creates the `retail_db` database with tables:
- `customer` - Customer information
- `orders` - Order transactions
- `product` - Product catalog
- `order_items` - Order line items

### 4. Generate Sample Data (Optional)

```bash
python generate_synthetic_data.py
```

### 5. Initialize Vector Store

**IMPORTANT:** Run this before starting the application!

```bash
python initialize.py
```

This script:
- Connects to the database
- Extracts schema information (DDL, columns, relationships)
- Builds ChromaDB vector store for RAG retrieval
- Validates the setup

### 6. Launch Application

```bash
python app.py
```

The Gradio interface will be available at `http://localhost:7860`

## 💬 Usage Examples

### Basic Queries
- "Show me the top 10 customers by total spending"
- "What are the most popular products?"
- "List all customers from California"

### Follow-up Queries (uses conversation memory)
1. "Show me top customers by spending"
2. "What about customers from Texas?" ← Understands context
3. "Add a filter for last 30 days" ← Modifies previous query

### Complex Queries
- "Find customers who haven't ordered in the last 90 days"
- "What's the monthly sales trend for 2024?"
- "Show product categories by revenue with average order value"

## 🧩 Component Details

### Schema Manager (`schema_manager.py`)
- Extracts table DDL using `SHOW CREATE TABLE`
- Queries `INFORMATION_SCHEMA` for column details
- Identifies foreign key relationships
- Provides 10 example queries for common use cases

### Vector Store Manager (`vector_store_manager.py`)
- Creates documents from schema (DDL, descriptions, examples)
- Embeds using OpenAI `text-embedding-ada-002`
- Stores in ChromaDB with persistence
- Retrieves top-k relevant documents via semantic search

### SQL Generator (`sql_generator.py`)
- Uses RAG to retrieve relevant schema context
- Generates SQL using ChatGPT with schema-aware prompts
- Provides optimization suggestions
- Validates syntax and explains queries

### Insight Generator (`insight_generator.py`)
- Analyzes query results for patterns
- Generates narrative insights (key findings, trends, recommendations)
- Explains SQL queries in plain language
- Creates concise summaries for memory

### Conversation Memory (`conversation_memory.py`)
- Stores last N conversation turns (default: 10)
- Detects follow-up questions via keyword analysis
- Provides context for query modification
- Tracks session statistics

### Query Service (`query_service.py`)
- Orchestrates entire pipeline
- Executes SQL against MySQL database
- Coordinates: RAG → SQL Gen → Execution → Insights
- Manages conversation history

## 🔧 Configuration

### Vector Store Settings (config.py)
```python
TOP_K_RESULTS = 4  # Number of schema documents to retrieve
VECTOR_STORE_PATH = DATA_DIR / "vector_store"
```

### Memory Settings
```python
# In query_service.py or app.py
query_service = QueryService(max_memory_turns=10)  # Adjust as needed
```

### LLM Model (config.py)
```python
OPENAI_MODEL = "gpt-3.5-turbo"  # or "gpt-4" for better results
EMBEDDING_MODEL = "text-embedding-ada-002"
```

## 📊 Database Schema

### Tables

**customer**
- `customer_id` (PK)
- `name`, `email`, `region`
- `signup_date`

**orders**
- `order_id` (PK)
- `customer_id` (FK → customer)
- `order_date`, `amount`

**product**
- `product_id` (PK)
- `name`, `category`, `price`
- `introduced_date`

**order_items**
- `order_item_id` (PK)
- `order_id` (FK → orders)
- `product_id` (FK → product)
- `quantity`

## 🐛 Troubleshooting

### Issue: "Vector store not found"
**Solution:** Run `python initialize.py` to build the vector store

### Issue: "Database connection error"
**Solution:** 
- Ensure MySQL is running
- Verify credentials in `.env`
- Create database: `python dbscripts.py`

### Issue: "OpenAI API error"
**Solution:** 
- Check API key in `.env`
- Verify API quota and billing

### Issue: "No results for query"
**Solution:**
- Ensure database has data
- Run `python generate_synthetic_data.py` to populate

## 🎨 UI Features

- **SQL Query Display:** Shows generated SQL with syntax highlighting
- **Results Table:** Interactive table with query results
- **AI Insights:** Business insights and recommendations
- **Query Explanation:** Educational explanations of SQL
- **Chat History:** Session statistics and conversation log
- **Follow-up Support:** Detects and handles contextual queries

## 📈 Performance Tips

1. **Rebuild Vector Store** after schema changes:
   ```python
   python initialize.py
   ```

2. **Optimize Memory Usage** by reducing `max_memory_turns`

3. **Use GPT-4** for complex queries (better accuracy)

4. **Index Database Tables** for faster query execution

## 🔐 Security Notes

- Never commit `.env` file with credentials
- Use read-only database user for production
- Validate and sanitize all generated SQL
- Implement rate limiting for API calls

## 📝 Future Enhancements

- [ ] Support for multiple databases (PostgreSQL, SQLite)
- [ ] Query result visualization (charts, graphs)
- [ ] Export results to CSV/Excel
- [ ] Query history persistence
- [ ] Custom schema annotations
- [ ] Multi-language support

## 📄 License

This project is for educational and demonstration purposes.

## 🤝 Contributing

Contributions welcome! Please test thoroughly before submitting PRs.

---

**Built with:** LangChain, OpenAI, ChromaDB, Gradio, MySQL
