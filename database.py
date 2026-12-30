
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "customer_support.db"


def get_connection():
    """Create and return a SQLite database connection."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create database tables and insert sample records."""

    with get_connection() as connection:

        # Customers table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT,
                account_status TEXT,
                membership_tier TEXT
            )
        """)

        # Orders table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                order_date TEXT,
                order_status TEXT,
                amount REAL,
                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id)
            )
        """)

        # Insert sample customers
        connection.executemany("""
            INSERT OR IGNORE INTO customers
            (customer_id, name, email, phone, account_status, membership_tier)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, "Rahul Sharma", "rahul@example.com",
             "9876543210", "Active", "Gold"),
            (2, "Priya Patel", "priya@example.com",
             "9876543211", "Active", "Silver"),
            (3, "Amit Verma", "amit@example.com",
             "9876543212", "Inactive", "Bronze")
        ])

        # Insert sample orders
        connection.executemany("""
            INSERT OR IGNORE INTO orders
            (order_id, customer_id, product_name, order_date,
             order_status, amount)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1001, 1, "Laptop", "2026-12-01", "Delivered", 65000.00),
            (1002, 1, "Wireless Mouse", "2026-12-03", "Shipped", 1500.00),
            (1003, 2, "Smartphone", "2026-12-04", "Processing", 35000.00),
            (1004, 3, "Keyboard", "2026-12-05", "Cancelled", 2500.00)
        ])

        connection.commit()


def get_customer_by_id(customer_id: int):
    """Retrieve a customer using the customer ID."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT *
            FROM customers
            WHERE customer_id = ?
        """, (customer_id,))

        result = cursor.fetchone()

        return dict(result) if result else None


def get_order_by_id(order_id: int):
    """Retrieve an order using the order ID."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT *
            FROM orders
            WHERE order_id = ?
        """, (order_id,))

        result = cursor.fetchone()

        return dict(result) if result else None


def get_orders_by_customer_id(customer_id: int):
    """Retrieve all orders belonging to a customer."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT *
            FROM orders
            WHERE customer_id = ?
            ORDER BY order_date DESC
        """, (customer_id,))

        return [dict(row) for row in cursor.fetchall()]
