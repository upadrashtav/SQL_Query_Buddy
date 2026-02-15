# Generating synthetic data
import requests
import json
import random
from datetime import datetime, timedelta
from config import MOCKAROO_API_KEY
from dbscripts import get_connection

# Lists for generating random data
FIRST_NAMES = ["John", "Jane", "Michael", "Sarah", "David", "Emma", "Robert", "Lisa", "William", "Jennifer"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
STATES = ["CA", "NY", "TX", "FL", "IL", "PA", "OH", "GA", "NC", "MI"]
CATEGORIES = ["Electronics", "Clothing", "Home", "Sports", "Books", "Toys", "Food", "Beauty", "Garden", "Automotive"]
PRODUCT_ADJECTIVES = ["Pro", "Ultra", "Premium", "Basic", "Deluxe", "Smart", "Classic", "Modern", "Vintage", "Elite"]
PRODUCT_NOUNS = ["Widget", "Gadget", "Tool", "Device", "Kit", "Set", "System", "Unit", "Pack", "Bundle"]

# Global counter for unique emails
email_counter = 0

MOCKAROO_URL = "https://api.mockaroo.com/api/generate"

def check_table_has_data(table_name):
    """Check if a table has any data."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0

def generate_customer_schema():
    """Generate schema for customer table."""
    return [
        {"name": "name", "type": "Full Name"},
        {"name": "email", "type": "Email Address"},
        {"name": "region", "type": "State"},
        {"name": "signup_date", "type": "Date"}
    ]

def generate_customer_data(count=1000):
    """Generate customer data locally."""
    global email_counter
    data = []
    
    for i in range(count):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        name = f"{first_name} {last_name}"
        # Use global counter to ensure unique emails across all batches
        email = f"{first_name.lower()}.{last_name.lower()}.{email_counter}@example.com"
        email_counter += 1
        
        region = random.choice(STATES)
        # Random date between 2020-01-01 and 2025-12-31
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2025, 12, 31)
        random_days = random.randint(0, (end_date - start_date).days)
        signup_date = (start_date + timedelta(days=random_days)).strftime("%Y-%m-%d")
        
        data.append({
            "name": name,
            "email": email,
            "region": region,
            "signup_date": signup_date
        })
    
    return data

def generate_product_schema():
    """Generate schema for product table."""
    return [
        {"name": "name", "type": "Product Name"},
        {"name": "category", "type": "Words"},
        {"name": "price", "type": "Money"},
        {"name": "introduced_date", "type": "Date"}
    ]

def generate_product_data(count=1000):
    """Generate product data locally."""
    data = []
    for i in range(count):
        adj = random.choice(PRODUCT_ADJECTIVES)
        noun = random.choice(PRODUCT_NOUNS)
        name = f"{adj} {noun}"
        category = random.choice(CATEGORIES)
        price = round(random.uniform(10, 5000), 2)
        # Random date between 2015-01-01 and 2025-12-31
        start_date = datetime(2015, 1, 1)
        end_date = datetime(2025, 12, 31)
        random_days = random.randint(0, (end_date - start_date).days)
        introduced_date = (start_date + timedelta(days=random_days)).strftime("%Y-%m-%d")
        
        data.append({
            "name": name,
            "category": category,
            "price": price,
            "introduced_date": introduced_date
        })
    return data

def generate_orders_schema(customer_count):
    """Generate schema for orders table."""
    return [
        {"name": "customer_id", "type": "Row Number"},
        {"name": "order_date", "type": "Date"},
        {"name": "amount", "type": "Money"}
    ]

def generate_orders_data(customer_count, count=1000):
    """Generate orders data locally."""
    data = []
    for i in range(count):
        customer_id = random.randint(1, customer_count)
        # Random date between 2020-01-01 and 2026-01-25
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2026, 1, 25)
        random_days = random.randint(0, (end_date - start_date).days)
        order_date = (start_date + timedelta(days=random_days)).strftime("%Y-%m-%d")
        amount = round(random.uniform(50, 10000), 2)
        
        data.append({
            "customer_id": customer_id,
            "order_date": order_date,
            "amount": amount
        })
    return data

def generate_order_items_schema(order_count, product_count):
    """Generate schema for order_items table."""
    return [
        {"name": "order_id", "type": "Row Number"},
        {"name": "product_id", "type": "Row Number"},
        {"name": "quantity", "type": "Number"}
    ]

def generate_order_items_data(order_count, product_count, count=1000):
    """Generate order items data locally."""
    data = []
    for i in range(count):
        order_id = random.randint(1, order_count)
        product_id = random.randint(1, product_count)
        quantity = random.randint(1, 10)
        
        data.append({
            "order_id": order_id,
            "product_id": product_id,
            "quantity": quantity
        })
    return data

def fetch_mockaroo_data(schema, count=1000):
    """Fetch data from Mockaroo API."""
    # Build query parameters
    params = {
        "key": MOCKAROO_API_KEY,
        "count": count,
        "array": "true"
    }
    
    # Add each field to the params
    for i, field in enumerate(schema):
        for key, value in field.items():
            params[f"fields[{i}][{key}]"] = str(value)
    
    response = requests.get(
        MOCKAROO_URL,
        params=params
    )
    
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"Mockaroo API error: {response.status_code} - {response.text}")

def insert_customer_data(data):
    """Insert customer data into database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    insert_query = """
        INSERT INTO customer (name, email, region, signup_date)
        VALUES (%s, %s, %s, %s)
    """
    
    values = [(row['name'], row['email'], row['region'], row['signup_date']) for row in data]
    
    cursor.executemany(insert_query, values)
    conn.commit()
    inserted_count = cursor.rowcount
    conn.close()
    
    return inserted_count

def insert_product_data(data):
    """Insert product data into database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    insert_query = """
        INSERT INTO product (name, category, price, introduced_date)
        VALUES (%s, %s, %s, %s)
    """
    
    values = [(row['name'], row['category'], row['price'], row['introduced_date']) for row in data]
    
    cursor.executemany(insert_query, values)
    conn.commit()
    inserted_count = cursor.rowcount
    conn.close()
    
    return inserted_count

def insert_orders_data(data):
    """Insert orders data into database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    insert_query = """
        INSERT INTO orders (customer_id, order_date, amount)
        VALUES (%s, %s, %s)
    """
    
    values = [(row['customer_id'], row['order_date'], row['amount']) for row in data]
    
    cursor.executemany(insert_query, values)
    conn.commit()
    inserted_count = cursor.rowcount
    conn.close()
    
    return inserted_count

def insert_order_items_data(data):
    """Insert order_items data into database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    insert_query = """
        INSERT INTO order_items (order_id, product_id, quantity)
        VALUES (%s, %s, %s)
    """
    
    values = [(row['order_id'], row['product_id'], row['quantity']) for row in data]
    
    cursor.executemany(insert_query, values)
    conn.commit()
    inserted_count = cursor.rowcount
    conn.close()
    
    return inserted_count

def get_table_count(table_name):
    """Get the count of rows in a table."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def populate_tables(rows_per_table=100000):
    """
    Populate all tables with synthetic data generated locally.
    Only populates if tables are empty.
    """
    # Generate data in batches to avoid memory issues
    batch_size = 1000
    batches = rows_per_table // batch_size
    
    print("Checking if tables need data...")
    
    # 1. Populate customers
    if not check_table_has_data('customer'):
        print(f"Populating customer table with {rows_per_table} rows...")
        total_inserted = 0
        
        for i in range(batches):
            data = generate_customer_data(batch_size)
            inserted = insert_customer_data(data)
            total_inserted += inserted
            print(f"  Batch {i+1}/{batches}: Inserted {inserted} customers (Total: {total_inserted})")
        
        print(f"✓ Customer table populated with {total_inserted} rows")
    else:
        print("✓ Customer table already has data, skipping...")
    
    # 2. Populate products
    if not check_table_has_data('product'):
        print(f"Populating product table with {rows_per_table} rows...")
        total_inserted = 0
        
        for i in range(batches):
            data = generate_product_data(batch_size)
            inserted = insert_product_data(data)
            total_inserted += inserted
            print(f"  Batch {i+1}/{batches}: Inserted {inserted} products (Total: {total_inserted})")
        
        print(f"✓ Product table populated with {total_inserted} rows")
    else:
        print("✓ Product table already has data, skipping...")
    
    # Get actual counts for foreign key references
    customer_count = get_table_count('customer')
    product_count = get_table_count('product')
    
    # 3. Populate orders
    if not check_table_has_data('orders'):
        print(f"Populating orders table with {rows_per_table} rows...")
        total_inserted = 0
        
        for i in range(batches):
            data = generate_orders_data(customer_count, batch_size)
            inserted = insert_orders_data(data)
            total_inserted += inserted
            print(f"  Batch {i+1}/{batches}: Inserted {inserted} orders (Total: {total_inserted})")
        
        print(f"✓ Orders table populated with {total_inserted} rows")
    else:
        print("✓ Orders table already has data, skipping...")
    
    # Get order count for foreign key references
    order_count = get_table_count('orders')
    
    # 4. Populate order_items
    if not check_table_has_data('order_items'):
        print(f"Populating order_items table with {rows_per_table} rows...")
        total_inserted = 0
        
        for i in range(batches):
            data = generate_order_items_data(order_count, product_count, batch_size)
            inserted = insert_order_items_data(data)
            total_inserted += inserted
            print(f"  Batch {i+1}/{batches}: Inserted {inserted} order items (Total: {total_inserted})")
        
        print(f"✓ Order_items table populated with {total_inserted} rows")
    else:
        print("✓ Order_items table already has data, skipping...")
    
    print("\n✓ All tables populated successfully!")

if __name__ == "__main__":
    # Run the population service
    populate_tables(rows_per_table=100000)
