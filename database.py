
import sqlite3
import os

DB_PATH = os.path.join("data", "analytics.db")


def get_connection():
    os.makedirs("data", exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY,
            tenant_id TEXT,
            department TEXT,
            product TEXT,
            amount REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS finance (
            id INTEGER PRIMARY KEY,
            tenant_id TEXT,
            department TEXT,
            category TEXT,
            budget REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY,
            tenant_id TEXT,
            department TEXT,
            employee_name TEXT,
            salary REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            tenant_id TEXT,
            department TEXT,
            customer_name TEXT,
            city TEXT
        )
    """)

    sample_data = {
        "sales": [
            ("T001", "Sales", "Laptop", 75000),
            ("T001", "Sales", "Mobile", 25000),
            ("T002", "Sales", "Tablet", 30000)
        ],
        "finance": [
            ("T001", "Finance", "Marketing", 500000),
            ("T001", "Finance", "Operations", 300000),
            ("T002", "Finance", "Research", 200000)
        ],
        "employees": [
            ("T001", "IT", "Rahul", 60000),
            ("T001", "Sales", "Priya", 45000),
            ("T002", "External", "John", 40000)
        ],
        "customers": [
            ("T001", "Sales", "Amit", "Pune"),
            ("T001", "Sales", "Sneha", "Mumbai"),
            ("T002", "Sales", "David", "London")
        ]
    }

    for table, rows in sample_data.items():
        cursor.execute(f"SELECT COUNT(*) FROM {table}")

        if cursor.fetchone()[0] == 0:
            if table == "sales":
                cursor.executemany(
                    "INSERT INTO sales (tenant_id, department, product, amount) VALUES (?, ?, ?, ?)",
                    rows
                )
            elif table == "finance":
                cursor.executemany(
                    "INSERT INTO finance (tenant_id, department, category, budget) VALUES (?, ?, ?, ?)",
                    rows
                )
            elif table == "employees":
                cursor.executemany(
                    "INSERT INTO employees (tenant_id, department, employee_name, salary) VALUES (?, ?, ?, ?)",
                    rows
                )
            elif table == "customers":
                cursor.executemany(
                    "INSERT INTO customers (tenant_id, department, customer_name, city) VALUES (?, ?, ?, ?)",
                    rows
                )

    conn.commit()
    conn.close()


def fetch_table_data(table_name, tenant_id=None, department=None):
    allowed_tables = ["sales", "finance", "employees", "customers"]

    if table_name not in allowed_tables:
        raise ValueError("Invalid table name")

    conn = get_connection()
    cursor = conn.cursor()

    query = f"SELECT * FROM {table_name} WHERE 1=1"
    params = []

    if tenant_id:
        query += " AND tenant_id = ?"
        params.append(tenant_id)

    if department:
        query += " AND department = ?"
        params.append(department)

    cursor.execute(query, params)
    columns = [description[0] for description in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    conn.close()
    return records
