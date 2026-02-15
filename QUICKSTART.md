# Quick Start Guide - SQL Query Buddy

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies (1 min)
```bash
cd "c:\Users\vmram\Python Code\SQL_Query_Buddy"
pip install -r requirements.txt
```

### Step 2: Setup Database (1 min)
```bash
# Create database and tables
python dbscripts.py

# Generate sample data (optional)
python generate_synthetic_data.py
```

### Step 3: Initialize Vector Store (2 min)
```bash
# This builds the RAG retriever - MUST RUN FIRST!
python initialize.py
```

Expected output:
```
===================================================================
SQL Query Buddy - Initialization Script
===================================================================

[1/3] Checking database connection...
✅ Connected to database: retail_db
✅ Found 4 tables: customer, orders, product, order_items

[2/3] Extracting database schema...
✅ Extracted schema for 4 tables
✅ Prepared 10 example queries

[3/3] Building vector store for RAG retrieval...
✅ Vector store created successfully
✅ Vector store test successful (2 results)

===================================================================
✅ Initialization Complete!
===================================================================
```

### Step 4: Launch Application (1 min)
```bash
python app.py
```

Open browser to: `http://localhost:7860`

## 💬 Try These Queries

### Simple Queries
```
"Show me the top 5 customers by total spending"
"What are the most popular product categories?"
"List all orders from the last 30 days"
```

### Follow-up Queries (Tests Conversational Memory)
```
1. "Show me top customers by spending"
2. "What about customers from California?"  ← Uses context!
3. "Show only those who joined this year"  ← Refines further!
```

### Complex Analytics
```
"Find customers who haven't ordered in 90 days"
"Show monthly sales trends with year-over-year comparison"
"Which product categories have the highest profit margins?"
```

## 🎯 What You'll See

### 1. Generated SQL Query
The AI generates optimized MySQL queries based on your question

### 2. Query Results
Interactive table showing the data retrieved

### 3. AI Insights
- **Key Findings:** Main takeaways from the data
- **Trends & Patterns:** What the numbers reveal
- **Business Impact:** Why it matters
- **Recommendations:** What to do next

### 4. Query Explanation
Simple explanation of what the SQL query does

### 5. Optimization Suggestions
Tips to make the query faster and more efficient

### 6. Chat History
Shows conversation flow and session statistics

## 🔧 Troubleshooting

### Problem: "ModuleNotFoundError"
**Fix:** Install dependencies
```bash
pip install -r requirements.txt
```

### Problem: "Database connection failed"
**Fix:** Check MySQL is running and credentials in `.env` are correct

### Problem: "Vector store not initialized"
**Fix:** Run initialization script
```bash
python initialize.py
```

### Problem: "OpenAI API error"
**Fix:** Verify your API key in `.env` file

## 📊 How It Works

```
User Question
    ↓
[Conversation Memory] ← Checks for follow-up context
    ↓
[RAG Retriever] ← Retrieves relevant schema (ChromaDB)
    ↓
[SQL Generator] ← Generates SQL using LLM + schema
    ↓
[Database Execution] ← Runs query on MySQL
    ↓
[Insight Generator] ← Analyzes results with LLM
    ↓
[Display Results] ← Shows SQL, data, insights
    ↓
[Update Memory] ← Stores for future context
```

## 🎨 Features Highlight

✅ **RAG-based Schema Retrieval** - Uses ChromaDB vector store  
✅ **Smart SQL Generation** - Context-aware query building  
✅ **AI Insights** - Business intelligence from results  
✅ **Conversational Memory** - Handles follow-up questions  
✅ **Query Optimization** - Suggests performance improvements  
✅ **Natural Explanations** - Explains SQL in plain English  

## 📝 Tips for Best Results

1. **Be Specific:** "Show top 10 customers by revenue in California" vs "show customers"

2. **Use Follow-ups:** Build on previous queries naturally
   - "Now filter by date range"
   - "What about different regions?"

3. **Ask for Analysis:** "Analyze sales trends" gets better insights than "show sales"

4. **Explore Examples:** Check the example queries embedded in the vector store

## 🔄 Reinitialize if Needed

If you change the database schema:
```bash
python initialize.py
```

This rebuilds the vector store with updated schema information.

## 🎉 Enjoy!

You now have a fully functional AI-powered SQL query assistant with:
- RAG-based schema retrieval
- LLM SQL generation
- Intelligent insights
- Conversational memory

Ask questions naturally and let the AI do the rest! 🚀
