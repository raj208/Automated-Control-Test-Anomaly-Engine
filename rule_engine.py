import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "audit_data.db"

def get_db_connection():
    return sqlite3.connect(DB_NAME)

def run_rule_engine():
    print("--- Starting Rule Engine Execution ---")
    conn = get_db_connection()
    
    # 1. Load Active Rules
    rules_df = pd.read_sql("SELECT * FROM rules_config WHERE status='Active'", conn)
    print(f"Loaded {len(rules_df)} active rules.")

    # 2. Load Transactions
    # In a real scenario, you might only load today's data. Here we load all.
    txns = pd.read_sql("SELECT * FROM transactions", conn)
    txns['timestamp'] = pd.to_datetime(txns['timestamp']) # Convert string to datetime objects
    print(f"Loaded {len(txns)} transactions for analysis.")
    
    anomalies = []

    # 3. Iterate through Rules and Apply Logic
    for _, rule in rules_df.iterrows():
        rule_id = rule['rule_id']
        rule_name = rule['rule_name']
        print(f"Executing Rule: {rule_name}...")

        violated_txns = pd.DataFrame()

        # --- RULE 1: High Value Transaction ---
        if rule_id == 1:
            threshold = rule['param_1']
            violated_txns = txns[txns['amount'] > threshold].copy()
            violated_txns['details'] = violated_txns['amount'].apply(lambda x: f"Amount {x} > {threshold}")

        # --- RULE 2: Velocity Breach (e.g., > 5 txns in 10 mins) ---
        elif rule_id == 2:
            limit_count = rule['param_1']
            time_window_mins = int(rule['param_2'])
            
            # Sort by account and time
            sorted_txns = txns.sort_values(['account_id', 'timestamp'])
            
            # Use rolling window to count txns in the last X minutes per account
            # We explicitly set the index to timestamp for rolling
            indexer = sorted_txns.set_index('timestamp').groupby('account_id').rolling(f'{time_window_mins}min')
            sorted_txns['txn_count'] = indexer['txn_id'].count().values

            # Filter where count exceeds limit
            violated_txns = sorted_txns[sorted_txns['txn_count'] > limit_count].copy()
            violated_txns['details'] = violated_txns['txn_count'].apply(lambda x: f"{int(x)} txns in {time_window_mins} mins")

        # --- RULE 3: Out-of-Hours Transaction (e.g., 1 AM - 4 AM) ---
        elif rule_id == 3:
            start_hour = int(rule['param_1'])
            end_hour = int(rule['param_2'])
            
            # Extract hour from timestamp
            violated_txns = txns[(txns['timestamp'].dt.hour >= start_hour) & 
                                 (txns['timestamp'].dt.hour < end_hour)].copy()
            
            violated_txns['details'] = violated_txns['timestamp'].apply(lambda x: f"Txn at {x.hour}:00 (Restricted {start_hour}-{end_hour})")

        # --- RULE 4: Dormant Account Activity ---
        elif rule_id == 4:
            violated_txns = txns[txns['is_dormant_account'] == 1].copy()
            violated_txns['details'] = "Activity in dormant account"

        # --- SAVE ANOMALIES IF FOUND ---
        if not violated_txns.empty:
            print(f" -> Found {len(violated_txns)} violations for {rule_name}")
            
            for _, row in violated_txns.iterrows():
                anomalies.append((
                    rule_id, 
                    rule_name, 
                    row['account_id'], 
                    row['txn_id'], 
                    row['timestamp'].strftime('%Y-%m-%d %H:%M:%S'), 
                    rule['severity'], 
                    row['details'],
                    'New' # Default Status
                ))

    # 4. Bulk Insert Anomalies into DB
    if anomalies:
        cursor = conn.cursor()
        cursor.executemany('''
            INSERT INTO exception_log 
            (rule_id, rule_name, account_id, txn_id, detected_at, severity, details, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', anomalies)
        conn.commit()
        print(f"\n[SUCCESS] Logged {len(anomalies)} anomalies to the database.")
    else:
        print("\n[INFO] No anomalies detected.")

    conn.close()

if __name__ == "__main__":
    run_rule_engine()