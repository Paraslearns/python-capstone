import pandas as pd
import matplotlib.pyplot as plt
import os
from pathlib import Path
import glob
import numpy as np

class MeterReading:
    """Represents a single energy reading."""
    def __init__(self, timestamp, kwh):
        self.timestamp = timestamp
        self.kwh = kwh

    def __repr__(self):
        return f"Reading({self.timestamp}, {self.kwh} kWh)"

class Building:
    """Represents a building and its energy data."""
    def __init__(self, name):
        self.name = name
        self.readings = [] 

    def add_reading(self, reading):
        if isinstance(reading, MeterReading):
            self.readings.append(reading)

    def calculate_total_consumption(self):
        return sum(r.kwh for r in self.readings)
    
    def get_average_consumption(self):
        if not self.readings:
            return 0
        return self.calculate_total_consumption() / len(self.readings)

    def generate_report(self):
        total = self.calculate_total_consumption()
        avg = self.get_average_consumption()
        return f"Building: {self.name} | Total: {total:.2f} kWh | Avg: {avg:.2f} kWh"

class BuildingManager:
    """Manages multiple building instances."""
    def __init__(self):
        self.buildings = {} 
    def get_or_create_building(self, name):
        if name not in self.buildings:
            self.buildings[name] = Building(name)
        return self.buildings[name]

def ingest_data(data_folder='data'):
    print(f"--- Starting Data Ingestion from /{data_folder} ---")
    all_files = Path(data_folder).glob('*.csv')
    df_list = []
    
    for file in all_files:
        try:
            df = pd.read_csv(file)
            
            required_cols = {'timestamp', 'kwh'}
            if not required_cols.issubset(df.columns):
                if 'building_name' not in df.columns:
                    building_name = file.stem.split('_')[0] 
                    df['building_name'] = file.stem 
                
                if not {'timestamp', 'kwh'}.issubset(df.columns):
                    raise ValueError(f"Missing required columns in {file}")

            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            df = df.dropna(subset=['timestamp']) 

            if 'building_name' not in df.columns:
                df['building_name'] = file.stem.replace('_usage', '')

            df_list.append(df)
            print(f"Successfully loaded: {file.name}")

        except Exception as e:
            print(f"Error loading {file.name}: {e}")

    if not df_list:
        raise FileNotFoundError("No valid CSV files found to process.")

    df_combined = pd.concat(df_list, ignore_index=True)
    return df_combined

def calculate_daily_totals(df):
    """Resamples data to calculate daily totals per building."""
    df_indexed = df.set_index('timestamp')
    daily_totals = df_indexed.groupby('building_name')['kwh'].resample('D').sum().reset_index()
    return daily_totals

def calculate_weekly_aggregates(df):
    """Calculates weekly average consumption."""
    df_indexed = df.set_index('timestamp')
    weekly_avg = df_indexed.groupby('building_name')['kwh'].resample('W').mean().reset_index()
    return weekly_avg

def building_wise_summary(df):
    """Generates summary statistics per building."""
    summary = df.groupby('building_name')['kwh'].agg(['mean', 'min', 'max', 'sum']).reset_index()
    summary.rename(columns={'sum': 'total_consumption'}, inplace=True)
    return summary
def generate_visualizations(df_daily, df_weekly, df_raw):
    print("--- Generating Visualizations ---")
    
    fig, axes = plt.subplots(3, 1, figsize=(12, 18))
    fig.suptitle('Campus Energy Consumption Dashboard', fontsize=20)

    for building in df_daily['building_name'].unique():
        subset = df_daily[df_daily['building_name'] == building]
        axes[0].plot(subset['timestamp'], subset['kwh'], label=building)
    
    axes[0].set_title('Daily Energy Consumption Trend (Last 3 Months)')
    axes[0].set_ylabel('Total kWh')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    weekly_pivot = df_weekly.pivot(index='timestamp', columns='building_name', values='kwh')
    avg_per_building = df_weekly.groupby('building_name')['kwh'].mean()
    
    colors = plt.cm.viridis(np.linspace(0, 1, len(avg_per_building)))
    axes[1].bar(avg_per_building.index, avg_per_building.values, color=colors)
    axes[1].set_title('Average Weekly Consumption per Building')
    axes[1].set_ylabel('Average kWh')
    axes[1].grid(axis='y', alpha=0.3)

    df_raw['hour'] = df_raw['timestamp'].dt.hour
    
    for building in df_raw['building_name'].unique():
        subset = df_raw[df_raw['building_name'] == building]
        if len(subset) > 1000:
            subset = subset.sample(1000) 
        axes[2].scatter(subset['hour'], subset['kwh'], label=building, alpha=0.5, s=10)

    axes[2].set_title('Consumption Distribution by Hour of Day')
    axes[2].set_xlabel('Hour of Day (0-23)')
    axes[2].set_ylabel('kWh Reading')
    axes[2].set_xticks(range(0, 24))
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)

    plt.tight_layout(rect=[0, 0.03, 1, 0.95]) 
    
    output_path = 'dashboard.png'
    plt.savefig(output_path)
    print(f"Dashboard saved to {output_path}")

def save_outputs_and_report(df_raw, building_summary):
    
    df_raw.to_csv('cleaned_energy_data.csv', index=False)
    print("Saved cleaned_energy_data.csv")

    building_summary.to_csv('building_summary.csv', index=False)
    print("Saved building_summary.csv")

    total_consumption = building_summary['total_consumption'].sum()
    highest_consumer = building_summary.loc[building_summary['total_consumption'].idxmax()]
    
    report_lines = [
        "EXECUTIVE SUMMARY: CAMPUS ENERGY USE",
        "====================================",
        f"Generated on: {pd.Timestamp.now()}",
        "",
        f"Total Campus Consumption: {total_consumption:,.2f} kWh",
        f"Highest Consuming Building: {highest_consumer['building_name']} ({highest_consumer['total_consumption']:,.2f} kWh)",
        "",
        "Building Performance Breakdown:",
        "-------------------------------"
    ]
    
    for index, row in building_summary.iterrows():
        line = f"- {row['building_name']}: Total={row['total_consumption']:,.2f}, Avg Reading={row['mean']:.2f}"
        report_lines.append(line)

    with open('summary.txt', 'w') as f:
        f.write('\n'.join(report_lines))
    
    print("Saved summary.txt")
    print("\n--- EXECUTIVE SUMMARY PREVIEW ---")
    print('\n'.join(report_lines))

def main():
    try:
        df = ingest_data()
    except Exception as e:
        print(f"Critical Error during ingestion: {e}")
        return

    manager = BuildingManager()
    print("Populating Object Model...")
    for _, row in df.iterrows():
        b = manager.get_or_create_building(row['building_name'])
        b.add_reading(MeterReading(row['timestamp'], row['kwh']))
    
    print(f"OOP Model populated with {len(manager.buildings)} buildings.")
    first_building = list(manager.buildings.values())[0]
    print(f"OOP Sample Report: {first_building.generate_report()}")

    daily_totals = calculate_daily_totals(df)
    weekly_avg = calculate_weekly_aggregates(df)
    b_summary = building_wise_summary(df)

    generate_visualizations(daily_totals, weekly_avg, df)

    save_outputs_and_report(df, b_summary)

if __name__ == "__main__":
    main()
