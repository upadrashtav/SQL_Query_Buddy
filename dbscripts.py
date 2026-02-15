# Creates MySQL database and related create_tables
import mysql.connector
from config import MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE

def get_connection(use_database=True):
    """Create and return a MySQL database connection."""
    if use_database:
        return mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
    else:
        return mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD
        )

def create_retail_db():
    conn = get_connection(use_database=False)
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS retail_db;")

    print("'retail_db' database created or already exists.")

    conn.commit()
    conn.close()

def create_tables():
    conn = get_connection()
    
    cursor=conn.cursor()

    customer_table = """
    CREATE TABLE IF NOT EXISTS customer(
        customer_id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE,
        region VARCHAR(100),
        signup_date DATE
        );
        """
    orders_table = """
    CREATE TABLE IF NOT EXISTS orders(
        order_id INT PRIMARY KEY AUTO_INCREMENT,
        customer_id INT,
        order_date DATE,
        amount DECIMAL(10,2),
        FOREIGN KEY (customer_id) REFERENCES customer(customer_id)
        );
    """
    product_table = """
    CREATE TABLE IF NOT EXISTS product(
        product_id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(100) NOT NULL,
        category VARCHAR(100),
        price DECIMAL(10,2),
        introduced_date DATE
        );
    """

    order_items_table = """
    CREATE TABLE IF NOT EXISTS order_items(
        order_item_id INT PRIMARY KEY AUTO_INCREMENT,
        order_id INT,
        product_id INT,
        quantity INT,
        FOREIGN KEY (order_id) REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES product(product_id)
        );
    """

    cursor.execute(customer_table)
    cursor.execute(orders_table)
    cursor.execute(product_table)
    cursor.execute(order_items_table)

    print("All 4 tables - Customer, Order, Product, and Order_Items - tables created successfully or already exist.")

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_retail_db()
    create_tables()
