import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_dummy_data():
    data_dir = 'data'
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"Created directory: {data_dir}")

    buildings = ['Building_A', 'Building_B', 'Building_C', 'Building_D']
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    date_range = pd.date_range(start=start_date, end=end_date, freq='H') # Hourly data

    print("Generating sample CSV files...")

    for building in buildings:
        consumption = []
        for dt in date_range:
            base = np.random.uniform(5, 15)
            if 9 <= dt.hour <= 18:
                base += np.random.uniform(10, 20) # Peak hours
            consumption.append(round(base, 2))

        df = pd.DataFrame({
            'timestamp': date_range,
            'kwh': consumption,
            'building_name': building 
        })

        filename = f"{data_dir}/{building}_usage.csv"
        df.to_csv(filename, index=False)
        print(f"Generated: {filename}")

    with open(f"{data_dir}/corrupt_file.csv", "w") as f:
        f.write("This is not a CSV\nJust random text\nto break things")
    print(f"Generated: {data_dir}/corrupt_file.csv (for error testing)")

if __name__ == "__main__":
    generate_dummy_data()
