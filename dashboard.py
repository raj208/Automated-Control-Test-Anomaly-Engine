import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

# Set Page Config
st.set_page_config(page_title="Audit Control Center", layout="wide")

DB_NAME = "audit_data.db"

def get_db_connection():
    return sqlite3.connect(DB_NAME)

# --- 1. Fetch Data Functions ---
def load_data():
    conn = get_db_connection()
    # Fetch Exceptions with Details
    query = """
    SELECT 
        e.exception_id, 
        e.rule_name, 
        e.severity, 
        e.account_id, 
        e.detected_at, 
        e.details, 
        e.status, 
        e.comments 
    FROM exception_log e
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def update_status(exception_id, new_status, comment):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE exception_log 
        SET status = ?, comments = ?, reviewed_by = 'Auditor_Admin' 
        WHERE exception_id = ?
    """, (new_status, comment, exception_id))
    conn.commit()
    conn.close()

# --- 2. Sidebar Filters & Actions ---
st.sidebar.header("Audit Actions")

# LOAD DATA
df = load_data()

# FILTER: Status
status_filter = st.sidebar.multiselect(
    "Filter by Status", 
    options=df['status'].unique(), 
    default=df['status'].unique()
)
filtered_df = df[df['status'].isin(status_filter)]

# --- 3. Main Dashboard Layout ---
st.title("🏦 Automated Control Test & Anomaly Detection Engine")

# KPI METRICS
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Anomalies", len(df))
col2.metric("Open Cases (New)", len(df[df['status'] == 'New']))
col3.metric("High Severity", len(df[df['severity'] == 'High']))
col4.metric("Reviewed", len(df[df['status'] != 'New']))

st.markdown("---")

# CHARTS ROW
c1, c2 = st.columns(2)

with c1:
    st.subheader("Anomalies by Rule")
    if not filtered_df.empty:
        rule_counts = filtered_df['rule_name'].value_counts().reset_index()
        rule_counts.columns = ['rule_name', 'count']
        fig = px.bar(rule_counts, x='rule_name', y='count', color='rule_name', title="Violation Distribution")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data to display.")

with c2:
    st.subheader("Anomalies by Severity")
    if not filtered_df.empty:
        severity_counts = filtered_df['severity'].value_counts().reset_index()
        severity_counts.columns = ['severity', 'count']
        fig2 = px.pie(severity_counts, values='count', names='severity', title="Severity Breakdown", hole=0.4)
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No data to display.")

st.markdown("---")

# --- 4. Detailed Data View & Feedback Loop ---
st.subheader("📋 Exception Management (Feedback Loop)")

# Display Table
st.dataframe(
    filtered_df.style.applymap(
        lambda x: 'background-color: #ffcccc' if x == 'New' else 'background-color: #ccffcc', 
        subset=['status']
    ),
    use_container_width=True
)

# ACTION FORM
st.sidebar.markdown("---")
st.sidebar.subheader("📝 Update Exception Status")

with st.sidebar.form("update_form"):
    # Dropdown to select Exception ID from the filtered list
    selected_id = st.selectbox("Select Exception ID", options=filtered_df['exception_id'].tolist())
    new_status = st.selectbox("Mark As", ["New", "Reviewed", "False Positive", "Escalated"])
    auditor_comment = st.text_area("Auditor Comments")
    
    submit_btn = st.form_submit_button("Update Status")

    if submit_btn:
        update_status(selected_id, new_status, auditor_comment)
        st.success(f"Updated ID {selected_id} to '{new_status}'")
        st.rerun() # Refresh app to show changes