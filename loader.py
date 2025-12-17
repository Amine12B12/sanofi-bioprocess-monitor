import os
import logging
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
from dotenv import load_dotenv

# Configure standard logging format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Load environment variables from .env file
load_dotenv()

# Constants
CSV_FILE_PATH = 'data/bioprocess_vitals.csv'
TARGET_TABLE = 'SENSOR_METRICS'

def get_snowflake_connection():
    """
    Establishes a connection to the Snowflake Data Warehouse
    using credentials stored in environment variables.
    """
    try:
        conn = snowflake.connector.connect(
            user=os.getenv("SNOWFLAKE_USER"),
            password=os.getenv("SNOWFLAKE_PASSWORD"),
            account=os.getenv("SNOWFLAKE_ACCOUNT"),
            warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
            database=os.getenv("SNOWFLAKE_DATABASE"),
            schema=os.getenv("SNOWFLAKE_SCHEMA")
        )
        return conn
    except Exception as e:
        logging.error(f"Failed to connect to Snowflake: {e}")
        raise

def run_etl_pipeline():
    """
    Main ETL function:
    1. Reads local CSV data.
    2. Provisions Snowflake infrastructure (DB, Schema, Table).
    3. Uploads data using optimized write_pandas method.
    """
    logging.info("Starting ETL pipeline execution...")

    # 1. READ DATA
    if not os.path.exists(CSV_FILE_PATH):
        logging.error(f"Source file not found: {CSV_FILE_PATH}")
        return

    try:
        df = pd.read_csv(CSV_FILE_PATH)
        # Snowflake standard practice: Convert column names to UPPERCASE
        df.columns = [col.upper() for col in df.columns]
        logging.info(f"Local data loaded. Rows: {len(df)}")
    except Exception as e:
        logging.error(f"Error reading CSV file: {e}")
        return

    conn = None
    try:
        # 2. CONNECT TO CLOUD
        conn = get_snowflake_connection()
        cursor = conn.cursor()

        # 3. INFRASTRUCTURE PROVISIONING (DDL)
        # Create Database and Schema if they do not exist
        db_name = os.getenv("SNOWFLAKE_DATABASE")
        schema_name = os.getenv("SNOWFLAKE_SCHEMA")

        logging.info("Verifying Snowflake infrastructure...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        cursor.execute(f"USE DATABASE {db_name}")
        cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {schema_name}")
        cursor.execute(f"USE SCHEMA {schema_name}")

        # Create Table Structure
        # Note: mapping pandas types to SQL types
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {TARGET_TABLE} (
            TIMESTAMP TIMESTAMP_NTZ,
            BATCH_ID VARCHAR(50),
            TEMPERATURE_C FLOAT,
            PH_LEVEL FLOAT,
            DISSOLVED_OXYGEN_PCT FLOAT,
            SENSOR_STATUS VARCHAR(20)
        )
        """
        cursor.execute(create_table_sql)
        logging.info(f"Table {TARGET_TABLE} verified.")

        # 4. LOAD DATA (Bulk Insert)
        logging.info("Initiating bulk data upload...")
        success, n_chunks, n_rows, _ = write_pandas(
            conn, 
            df, 
            TARGET_TABLE,
            quote_identifiers=False # Avoids issues with case sensitivity
        )

        if success:
            logging.info(f"Pipeline completed successfully. {n_rows} rows inserted into {TARGET_TABLE}.")
        else:
            logging.error("Data upload failed during write_pandas operation.")

    except Exception as e:
        logging.error(f"Critical error during pipeline execution: {e}")
    
    finally:
        # 5. CLEANUP
        if conn:
            cursor.close()
            conn.close()
            logging.info("Database connection closed.")

if __name__ == "__main__":
    run_etl_pipeline()