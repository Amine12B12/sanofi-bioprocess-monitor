# 🧬 Bio-Reactor Digital Twin: End-to-End Data Pipeline

![Python](https://img.shields.io/badge/Python-3.11-blue) ![Snowflake](https://img.shields.io/badge/Snowflake-Data_Cloud-29b5e8) ![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-ff4b4b)

## 📋 Project Overview
This project simulates a **pharmaceutical manufacturing environment** (vaccine production). It demonstrates a complete Data Engineering pipeline handling time-series data from bio-reactors to monitor Critical Process Parameters (CPP) like Temperature, pH, and Dissolved Oxygen.

**Goal:** Ensure batch quality compliance (GMP) by detecting process anomalies in real-time.

## 🏗️ Architecture

The pipeline follows an **ELT (Extract, Load, Transform)** pattern:

1.  **IoT Simulation (Python):** Generates synthetic sensor data with realistic noise and injected anomalies (e.g., cooling system failure).
2.  **Ingestion (Python & Snowflake Connector):** Securely uploads raw logs to **Snowflake** using the `write_pandas` optimized API.
3.  **Transformation (SQL):** A Snowflake View (`GOLD_BATCH_QUALITY`) aggregates data by hour and applies business logic to flag 'CRITICAL' batches.
4.  **Visualization (Streamlit):** An interactive dashboard for Process Engineers to monitor live batch trends.

## 🛠️ Tech Stack
* **Language:** Python 3.11
* **Cloud Data Warehouse:** Snowflake (AWS Region)
* **Orchestration/ETL:** Custom Python Scripts
* **Visualization:** Streamlit + Plotly
* **Libraries:** `pandas`, `numpy`, `snowflake-connector-python`, `python-dotenv`

## 🚀 How to Run

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/Amine12B12/sanofi-bioprocess-data.git](https://github.com/Amine12B12/sanofi-bioprocess-data.git)
    cd sanofi-bioprocess-data
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Credentials:**
    Create a `.env` file at the root with your Snowflake credentials:
    ```ini
    SNOWFLAKE_USER=your_user
    SNOWFLAKE_PASSWORD=your_password
    SNOWFLAKE_ACCOUNT=your_account_id
    SNOWFLAKE_WAREHOUSE=COMPUTE_WH
    SNOWFLAKE_DATABASE=SANOFI_DB
    SNOWFLAKE_SCHEMA=RAW_DATA
    ```

4.  **Run the Pipeline:**
    ```bash
    # Generate data and Load to Snowflake
    python generator.py
    python loader.py
    
    # Launch the Dashboard
    streamlit run app.py
    ```

## 📊 Dashboard Preview
The dashboard allows users to select a specific Batch ID and visualize the stability of pH and Temperature against quality thresholds.

---

*Project created for educational purposes / Portfolio.*
<img width="1687" height="848" alt="image" src="https://github.com/user-attachments/assets/3e3c40c0-88b4-4ac9-bac4-fe204d9fe16c" />
