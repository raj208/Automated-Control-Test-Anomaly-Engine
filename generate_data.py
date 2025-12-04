import sqlite3
import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta
import uuid

# Initialize Faker and DB connection
fake = Faker()
DB_NAME = "audit_data.db"

def get_db_connection():
    return sqlite3.connect(DB_NAME)

# --- Helper Functions ---
def generate_account_ids(n=50):
    """Generate a pool of 50 account IDs to simulate repeated user activity."""
    return [fake.iban() for _ in range(n)]

def random_timestamp():
    """Generate a random timestamp within the last 30 days."""
    start_date = datetime.now() - timedelta(days=30)
    return fake.date_time_between(start_date=start_date, end_date='now')

# --- Data Generation Logic ---
def generate_synthetic_data(num_normal=1000):
    print(f"Generating {num_normal} normal transactions...")
    
    accounts = generate_account_ids()
    data = []

    # 1. Generate Normal Transactions (Noise)
    for _ in range(num_normal):
        txn = {
            'txn_id': str(uuid.uuid4()),
            'account_id': random.choice(accounts),
            'timestamp': random_timestamp(),
            'amount': round(random.uniform(10, 50000), 2), # Normal amounts
            'txn_type': random.choice(['Debit', 'Credit']),
            'channel': random.choice(['ATM', 'UPI', 'NetBanking', 'Branch']),
            'balance_after_txn': round(random.uniform(1000, 500000), 2),
            'is_dormant_account': False
        }
        data.append(txn)

    print("Injecting anomalies to test rules...")

    # 2. Inject Rule 1: High Value Transactions (> 1,00,000)
    for _ in range(20):
        data.append({
            'txn_id': str(uuid.uuid4()),
            'account_id': random.choice(accounts),
            'timestamp': random_timestamp(),
            'amount': round(random.uniform(150000, 1000000), 2), # High Value
            'txn_type': 'Debit',
            'channel': 'NetBanking',
            'balance_after_txn': round(random.uniform(1000000, 5000000), 2),
            'is_dormant_account': False
        })

    # 3. Inject Rule 2: Velocity Breach (Many txns in short time)
    # We pick one account and spam 8 transactions in 5 minutes
    target_acc = random.choice(accounts)
    base_time = random_timestamp()
    for i in range(8):
        data.append({
            'txn_id': str(uuid.uuid4()),
            'account_id': target_acc,
            'timestamp': base_time + timedelta(minutes=i), # 1 minute apart
            'amount': round(random.uniform(500, 2000), 2),
            'txn_type': 'Debit',
            'channel': 'UPI',
            'balance_after_txn': 50000 - (i*1000),
            'is_dormant_account': False
        })

    # 4. Inject Rule 3: Out-of-Hours (1 AM - 4 AM)
    for _ in range(15):
        # Create a time between 1 AM and 4 AM
        date_part = datetime.now() - timedelta(days=random.randint(1, 10))
        weird_time = date_part.replace(hour=2, minute=random.randint(0, 59))
        
        data.append({
            'txn_id': str(uuid.uuid4()),
            'account_id': random.choice(accounts),
            'timestamp': weird_time,
            'amount': round(random.uniform(1000, 20000), 2),
            'txn_type': 'Debit',
            'channel': 'ATM',
            'balance_after_txn': round(random.uniform(5000, 20000), 2),
            'is_dormant_account': False
        })

    # 5. Inject Rule 4: Dormant Account Activity
    for _ in range(10):
        data.append({
            'txn_id': str(uuid.uuid4()),
            'account_id': random.choice(accounts),
            'timestamp': random_timestamp(),
            'amount': round(random.uniform(5000, 50000), 2),
            'txn_type': 'Credit',
            'channel': 'Branch',
            'balance_after_txn': round(random.uniform(5000, 50000), 2),
            'is_dormant_account': True # FLAG IS TRUE
        })

    return pd.DataFrame(data)

def save_to_db():
    df = generate_synthetic_data(num_normal=1000)
    
    # Convert timestamp to string for SQLite compatibility
    df['timestamp'] = df['timestamp'].astype(str)

    conn = get_db_connection()
    # Use 'append' to add to existing table
    df.to_sql('transactions', conn, if_exists='append', index=False)
    
    count = pd.read_sql("SELECT COUNT(*) as cnt FROM transactions", conn).iloc[0]['cnt']
    conn.close()
    
    print("------------------------------------------------")
    print(f"[SUCCESS] Data Generation Complete!")
    print(f"[INFO] Total Transactions in DB: {count}")
    print("------------------------------------------------")

if __name__ == "__main__":
    save_to_db()