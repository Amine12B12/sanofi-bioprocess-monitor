import pandas as pd
import numpy as np
import datetime
import random
import os
import logging
from typing import List

# Configure logging to look professional
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# --- Configuration Constants ---
# Ideal parameters based on standard mammalian cell culture processes
BATCH_DURATION_HOURS = 24
SAMPLING_INTERVAL_MINUTES = 5
IDEAL_TEMP_CELSIUS = 37.0
IDEAL_PH = 7.2
IDEAL_DISSOLVED_OXYGEN_PCT = 40.0 

def generate_batch_data(batch_id: str) -> pd.DataFrame:
    """
    Generates synthetic sensor data for a single bio-reactor batch.
    Includes random noise and specific anomalies for data quality testing.

    Args:
        batch_id (str): Unique identifier for the production batch.

    Returns:
        pd.DataFrame: Time-series data containing sensor metrics.
    """
    
    # Create time index
    # Random start date within the last 30 days
    start_time = datetime.datetime.now() - datetime.timedelta(days=random.randint(0, 30))
    num_steps = int(BATCH_DURATION_HOURS * 60 / SAMPLING_INTERVAL_MINUTES)
    
    timestamps = [
        start_time + datetime.timedelta(minutes=i * SAMPLING_INTERVAL_MINUTES) 
        for i in range(num_steps)
    ]
    
    n_samples = len(timestamps)

    # 1. Temperature Generation (Gaussian distribution)
    # Simulating stable control loop with minor fluctuations
    temp_noise = np.random.normal(0, 0.1, n_samples)
    temperature = IDEAL_TEMP_CELSIUS + temp_noise

    # 2. pH Generation (Linear drift + Noise)
    # Simulating natural acidification due to cell metabolism
    ph_drift = np.linspace(0, -0.3, n_samples) 
    ph_noise = np.random.normal(0, 0.05, n_samples)
    ph_level = IDEAL_PH + ph_drift + ph_noise

    # 3. Dissolved Oxygen (DO) Generation
    # Simulating consumption by cells and regulation attempts
    do_base = np.linspace(IDEAL_DISSOLVED_OXYGEN_PCT, 30.0, n_samples)
    do_noise = np.random.normal(0, 1.5, n_samples)
    dissolved_oxygen = do_base + do_noise

    # --- ANOMALY INJECTION (For QA/Alerting pipelines) ---
    # Scenario: Cooling system failure causing temperature spike at mid-batch
    anomaly_start_idx = n_samples // 2
    anomaly_duration_steps = 12  # 1 hour duration (12 * 5 mins)
    anomaly_end_idx = anomaly_start_idx + anomaly_duration_steps
    
    # Injecting a +2.0°C spike
    temperature[anomaly_start_idx:anomaly_end_idx] += 2.0 
    
    # Assemble DataFrame
    df = pd.DataFrame({
        'timestamp': timestamps,
        'batch_id': batch_id,
        'temperature_c': np.round(temperature, 2),
        'ph_level': np.round(ph_level, 2),
        'dissolved_oxygen_pct': np.round(dissolved_oxygen, 2),
        'sensor_status': 'OPERATIONAL'
    })

    return df

def main():
    """Main execution function."""
    batches_to_generate = ['BATCH-2025-001', 'BATCH-2025-002', 'BATCH-2025-003']
    output_dir = 'data'
    output_file = 'bioprocess_vitals.csv'
    
    all_batches_data = []

    logging.info("Starting bio-process simulation...")
    
    for batch in batches_to_generate:
        logging.info(f"Generating data for {batch}...")
        df_batch = generate_batch_data(batch)
        all_batches_data.append(df_batch)

    # Concatenate all batches
    final_df = pd.concat(all_batches_data, ignore_index=True)
    
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    file_path = os.path.join(output_dir, output_file)
    final_df.to_csv(file_path, index=False)
    
    logging.info(f"Simulation complete. Data saved to: {file_path}")
    logging.info(f"Total records generated: {len(final_df)}")
    logging.info(f"Data preview:\n{final_df.head()}")

if __name__ == "__main__":
    main()