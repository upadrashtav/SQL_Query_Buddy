# 🚀 SQL Query Buddy - Complete Setup & Usage Guide

## 📋 Table of Contents
1. [What's New](#whats-new)
2. [Quick Start](#quick-start)
3. [Architecture](#architecture)
4. [Features](#features)
5. [Usage Examples](#usage-examples)
6. [Troubleshooting](#troubleshooting)

## 🎉 What's New

Your SQL Query Buddy has been enhanced with powerful AI capabilities:

### ✅ RAG-Based Schema Retrieval
- **ChromaDB Vector Store** for semantic search of database schema
- Stores table DDL, column descriptions, and example queries
- Retrieves relevant context for accurate SQL generation

### ✅ LLM-Powered SQL Generation
- Converts natural language to MySQL queries
- Uses GPT-3.5-turbo with schema context from RAG
- Provides optimization suggestions
- Validates and explains generated queries

### ✅ Intelligent Insights
- Analyzes query results with AI
- Identifies trends and patterns
- Offers business recommendations
- Explains queries in simple terms

### ✅ Conversational Memory
- Remembers last 10 interactions
- Handles follow-up questions like:
  - "What about California?" (after asking about customers)
  - "Show more details" (refines previous query)
  - "Add a date filter" (modifies existing query)

## 🚀 Quick Start

### Option 1: Using the Launcher (Easiest)

```bash
# Double-click run.bat or run in terminal:
run.bat
```

Then select:
1. First time: Choose option 6 → 4 → 5 → 2 → 1
2. Regular use: Choose option 1

### Option 2: Manual Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create database and tables
python dbscripts.py

# 3. Generate sample data (optional)
python generate_synthetic_data.py

# 4. Initialize vector store (REQUIRED!)
python initialize.py

# 5. Launch application
python app.py
```

Open browser to: http://localhost:7860

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interface (Gradio)                  │
│                         app.py                              │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│              Query Service (Orchestrator)                   │
│                   query_service.py                          │
└───┬─────────┬─────────┬─────────┬──────────┬───────────────┘
    │         │         │         │          │
    ▼         ▼         ▼         ▼          ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌──────────────┐
│ Schema │ │ Vector │ │  SQL   │ │Insight │ │Conversation  │
│Manager │ │ Store  │ │Generator│ │Generator│ │   Memory     │
│        │ │(Chroma)│ │  (LLM) │ │  (LLM) │ │              │
└────────┘ └────────┘ └────────┘ └────────┘ └──────────────┘
    │         │         │         │
    ▼         ▼         ▼         ▼
┌─────────────────────────────────────────────────────────────┐
│                  MySQL Database (retail_db)                 │
│    Tables: customer, orders, product, order_items          │
└─────────────────────────────────────────────────────────────┘
```

### Component Flow

```
User Question
    ↓
[1] Conversation Memory - Check for follow-up context
    ↓
[2] Vector Store (RAG) - Retrieve relevant schema
    ↓
[3] SQL Generator (LLM) - Generate SQL using schema context
    ↓
[4] MySQL Database - Execute SQL query
    ↓
[5] Insight Generator (LLM) - Analyze results
    ↓
[6] Update Memory - Store interaction for future context
    ↓
Display Results (SQL + Data + Insights + Explanation)
```

## 🎯 Features

### 1. Natural Language to SQL
Ask questions naturally:
- "Show me top 10 customers by spending"
- "What are the most popular products?"
- "Find customers who haven't ordered in 90 days"

### 2. Smart Follow-ups
Build on previous questions:
```
You: "Show top customers by revenue"
AI: [Shows results]

You: "What about California only?"
AI: [Understands you want to filter the previous query by region]

You: "Show their email addresses"
AI: [Adds email column to the query]
```

### 3. Business Insights
For every query, get:
- **Key Findings:** Most important takeaways
- **Trends & Patterns:** What the data reveals
- **Business Impact:** Why it matters
- **Recommendations:** What to do next

### 4. Query Optimization
Receive suggestions to improve query performance:
- Index recommendations
- JOIN optimization
- WHERE clause improvements
- Better use of LIMIT

### 5. Educational Explanations
Learn SQL with plain English explanations:
- What the query does
- Why specific operations are used
- How tables are joined
- What the results mean

## 💬 Usage Examples

### Example 1: Basic Analytics
```
Question: "Show me total sales by product category"

Generated SQL:
SELECT 
    p.category,
    COUNT(DISTINCT oi.order_id) as total_orders,
    SUM(oi.quantity * p.price) as total_revenue
FROM product p
JOIN order_items oi ON p.product_id = oi.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;

Insights:
- Electronics leads with $125,430 in revenue
- Strong performance in Q4 across all categories
- Recommend increasing inventory for top 2 categories
```

### Example 2: Customer Analysis
```
Question: "Find customers who haven't ordered in the last 90 days"

Generated SQL:
SELECT 
    c.customer_id,
    c.name,
    c.email,
    MAX(o.order_date) as last_order_date,
    DATEDIFF(CURDATE(), MAX(o.order_date)) as days_since_order
FROM customer c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name, c.email
HAVING days_since_order > 90 OR days_since_order IS NULL
ORDER BY days_since_order DESC;

Insights:
- 47 customers identified as inactive
- Average time since last order: 135 days
- Recommend re-engagement campaign
```

### Example 3: Follow-up Conversation
```
1. You: "Show me monthly sales trends"
   AI: [Shows monthly aggregated sales data]

2. You: "What about year-over-year comparison?"
   AI: [Modifies query to include YoY comparison]
   
3. You: "Focus on Q4 only"
   AI: [Adds WHERE clause for Q4 months]
```

## 🔧 Configuration

### Environment Variables (.env)
```env
# OpenAI Configuration
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-3.5-turbo

# MySQL Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DB=retail_db
```

### Application Settings (config.py)
```python
# Vector Store
TOP_K_RESULTS = 4  # Number of schema documents to retrieve

# Memory
max_memory_turns = 10  # Conversation history length

# Model
OPENAI_MODEL = "gpt-3.5-turbo"  # or "gpt-4"
```

## 🧪 Testing

Run the test suite to verify everything works:

```bash
python test_components.py
```

Tests include:
1. Database connection
2. Schema extraction
3. Vector store search
4. SQL generation
5. Insight generation
6. Conversation memory
7. End-to-end pipeline

## 🐛 Troubleshooting

### Issue: "Vector store not initialized"
**Solution:**
```bash
python initialize.py
```

### Issue: "Database connection error"
**Check:**
- MySQL server is running
- Credentials in `.env` are correct
- Database exists: `python dbscripts.py`

### Issue: "OpenAI API error"
**Check:**
- API key in `.env` is valid
- You have API credits
- Internet connection is working

### Issue: "No results for query"
**Solution:**
```bash
# Generate sample data
python generate_synthetic_data.py
```

### Issue: "Module not found"
**Solution:**
```bash
pip install -r requirements.txt
```

## 📊 Database Schema

### Tables

**customer**
- customer_id (PK)
- name, email, region
- signup_date

**orders**
- order_id (PK)
- customer_id (FK)
- order_date, amount

**product**
- product_id (PK)
- name, category, price
- introduced_date

**order_items**
- order_item_id (PK)
- order_id (FK)
- product_id (FK)
- quantity

## 📚 Additional Resources

- **README.md** - Complete documentation
- **QUICKSTART.md** - 5-minute quick start
- **ENHANCEMENT_SUMMARY.md** - Technical details
- **test_components.py** - Component testing

## 🎨 UI Features

The Gradio interface includes:
- **Question Input:** Natural language query box
- **Generated SQL:** Syntax-highlighted SQL code
- **Results Table:** Interactive data table
- **AI Insights:** Business insights and recommendations
- **Query Explanation:** Educational SQL explanation
- **Optimization Tips:** Performance improvement suggestions
- **Chat History:** Session stats and conversation log

## 🔐 Security Notes

- Store API keys in `.env` (never commit to git)
- Use read-only DB user in production
- Validate generated SQL before execution
- Implement rate limiting for API calls
- Monitor OpenAI API usage and costs

## 💰 Cost Estimation

Typical query cost:
- Embedding (retrieval): ~$0.0001
- SQL Generation: ~$0.001-0.003
- Insight Generation: ~$0.002-0.005

**Average per query:** ~$0.003-0.008

For 100 queries: ~$0.30-0.80

## 📈 Performance Tips

1. **Use GPT-4 for complex queries** (better accuracy)
2. **Adjust memory window** based on needs
3. **Rebuild vector store** after schema changes
4. **Add database indexes** for faster queries
5. **Monitor execution times** in UI

## 🤝 Support

Having issues? Check:
1. Test suite: `python test_components.py`
2. Initialization: `python initialize.py`
3. Documentation: README.md
4. Error messages in console

## 🎉 Enjoy!

You now have a powerful AI database assistant with:
- ✅ Natural language querying
- ✅ Intelligent SQL generation
- ✅ Business insights
- ✅ Conversational memory
- ✅ Follow-up support

Start asking questions and let AI handle the SQL! 🚀

---

**Version:** 2.0 (Enhanced with RAG + LLM)  
**Last Updated:** January 31, 2026  
**Built with:** Python, LangChain, OpenAI, ChromaDB, Gradio, MySQL
