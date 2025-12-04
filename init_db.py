import sqlite3
import pandas as pd
import os

# Define the database file name
DB_NAME = "audit_data.db"

def init_db():
    # Remove old DB if exists to start fresh
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        print(f"Removed old {DB_NAME}")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Create Transactions Table (The Raw Data)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS transactions (
        txn_id TEXT PRIMARY KEY,
        account_id TEXT,
        timestamp DATETIME,
        amount REAL,
        txn_type TEXT,
        channel TEXT,
        balance_after_txn REAL,
        is_dormant_account BOOLEAN
    )
    ''')

    # 2. Create Rules Configuration Table (Dynamic Rules)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS rules_config (
        rule_id INTEGER PRIMARY KEY,
        rule_name TEXT,
        description TEXT,
        severity TEXT,
        status TEXT, -- Active/Inactive
        logic_type TEXT, -- threshold, time_window, conditional
        param_1 REAL, -- e.g., amount threshold
        param_2 REAL -- e.g., time window in minutes
    )
    ''')

    # 3. Create Exception Log Table (Audit Results + Feedback Loop)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS exception_log (
        exception_id INTEGER PRIMARY KEY AUTOINCREMENT,
        rule_id INTEGER,
        rule_name TEXT,
        account_id TEXT,
        txn_id TEXT,
        detected_at DATETIME,
        severity TEXT,
        details TEXT,
        status TEXT DEFAULT 'New', -- New, Reviewed, False Positive
        reviewed_by TEXT,
        comments TEXT,
        FOREIGN KEY (rule_id) REFERENCES rules_config (rule_id),
        FOREIGN KEY (txn_id) REFERENCES transactions (txn_id)
    )
    ''')

    # 4. Insert Initial Configurable Rules (Based on your prompt)
    rules_data = [
        (1, 'High Value Txn', 'Transactions above threshold', 'High', 'Active', 'threshold', 100000, 0),
        (2, 'Velocity Breach', 'Too many txns in short window', 'High', 'Active', 'velocity', 5, 10), # 5 txns in 10 mins
        (3, 'Out-of-Hours Txn', 'Activity during unusual hours', 'Medium', 'Active', 'time_window', 1, 4), # 1 AM to 4 AM
        (4, 'Dormant Account Activity', 'Txn in previously dormant account', 'High', 'Active', 'flag', 0, 0),
        (5, 'Negative Balance', 'Balance below zero', 'High', 'Active', 'conditional', 0, 0),
        (6, 'Suspicious Channel', 'Pattern check (e.g. multiple failures)', 'Medium', 'Active', 'pattern', 0, 0),
        (7, 'Rapid Reversal', 'Debit followed by Credit of same amt', 'Medium', 'Active', 'pattern', 0, 5) # within 5 mins
    ]

    cursor.executemany('''
    INSERT INTO rules_config (rule_id, rule_name, description, severity, status, logic_type, param_1, param_2)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', rules_data)

    conn.commit()
    conn.close()
    print("Database initialized successfully!")
    print(f"Created tables in {DB_NAME}: transactions, rules_config, exception_log")
    print("Default rules inserted.")

if __name__ == "__main__":
    init_db()