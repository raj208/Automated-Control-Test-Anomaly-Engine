# 🏦 Automated Control Test & Anomaly Detection Engine

### *Internal Audit Automation Tool for Banking Transactions*

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Framework-Streamlit-red)
![Database](https://img.shields.io/badge/Database-SQLite-lightgrey)
![Status](https://img.shields.io/badge/Status-Completed-success)

## 📌 Project Overview
The **Automated Control Test Engine** is a Python-based system designed to simulate how Internal Audit teams in banks identify fraud, operational errors, and policy violations.

Instead of manual sampling, this system ingests **100% of transactional data**, runs it against a configurable **Rule Engine**, and generates an audit-ready **Exception Log**. It includes an interactive **Streamlit Dashboard** that allows auditors to review anomalies and mark them as "Reviewed" or "False Positive," creating a full audit trail.

---

## 🚀 Key Features
* **End-to-End ETL Pipeline:** Ingests raw transactional data, cleans it, and loads it into a relational database.
* **Hybrid Rule Engine:** Combines SQL (for speed) and Python (for complex logic) to detect anomalies.
* **7 Configurable Control Tests:** Pre-built logic to catch common banking fraud patterns (Velocity, Structuring, Dormant Activity).
* **Interactive Dashboard:** A web interface to visualize risk trends and drill down into specific transactions.
* **Audit Feedback Loop:** Allows auditors to update the status of an anomaly (New → Reviewed → Escalated) directly from the UI.
* **Dynamic Configuration:** Rules are stored in the database, allowing threshold adjustments without code changes.

---

## 🛠️ Technology Stack
* **Language:** Python 3.10+
* **Data Processing:** Pandas, NumPy
* **Database:** SQLite (SQLAlchemy)
* **Visualization:** Streamlit, Plotly Express
* **Data Simulation:** Faker (for generating realistic synthetic banking data)

---

## ⚙️ Architecture
1.  **Data Ingestion:** Synthetic banking data (Accounts, Transactions) is generated and stored in SQLite.
2.  **Rule Engine:** The Python engine fetches "Active" rules from the `rules_config` table and applies them to the data.
3.  **Exception Handling:** Violations are logged into the `exception_log` table with severity scores.
4.  **Presentation Layer:** Streamlit fetches the exceptions and presents them for auditor review.

---

## 🛡️ implemented Control Tests (Rules)

| ID | Rule Name | Logic / Description | Severity |
| :--- | :--- | :--- | :--- |
| **1** | **High Value Transaction** | Flags transactions exceeding dynamic thresholds (e.g., > ₹1,00,000). | High |
| **2** | **Velocity Breach** | Detects rapid movement (e.g., > 5 transactions in 10 minutes). | High |
| **3** | **Out-of-Hours Activity** | Flags transactions occurring during restricted windows (e.g., 1 AM - 4 AM). | Medium |
| **4** | **Dormant Account Activity** | Activity detected in accounts previously flagged as 'Dormant'. | High |
| **5** | **Negative Balance** | Flags accounts where the balance drops below zero. | High |
| **6** | **Suspicious Channel** | Detects unusual channel patterns (e.g., unexpected API/UPI spikes). | Medium |
| **7** | **Rapid Reversal** | Flags a Debit followed immediately by a Credit of the same amount (Circular Flow). | Medium |

---

## 📸 Screenshots
*(Add screenshots of your dashboard here. It makes the repo look professional)*

**1. Dashboard Overview**
![Dashboard View](https://via.placeholder.com/800x400?text=Dashboard+Screenshot+Placeholder)

**2. Audit Feedback Loop**
![Feedback Loop](https://via.placeholder.com/800x400?text=Feedback+Loop+Placeholder)

---

## 💻 Installation & Usage

### 1. Clone the Repository
```bash
git clone [https://github.com/your-username/audit-engine.git](https://github.com/your-username/audit-engine.git)
cd audit-engine