Campus Energy-Use Dashboard

Overview:

This capstone project implements an end-to-end data pipeline for analyzing and visualizing campus energy consumption. The system reads raw CSV meter data, cleans and aggregates it, models the data using Object-Oriented Programming (OOP) principles, and generates visual dashboards to aid administrative decision-making.

Features

Data Ingestion: Automatically detects and merges multiple CSV files from the /data/ directory.

Robust Error Handling: Skips corrupt files and logs errors without crashing.

OOP Design: Utilizes Building and MeterReading classes to model the physical system.

Aggregation: Calculates daily totals, weekly averages, and building-specific statistics.

Visualization: Generates a unified dashboard (dashboard.png) containing:

Daily consumption trend lines.

Average weekly usage bar charts.

Hourly peak consumption scatter plots.

Reporting: Exports cleaned data and a text-based executive summary
