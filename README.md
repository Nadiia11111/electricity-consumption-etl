# Electricity Consumption ETL Pipeline

This project implements a simple ETL (Extract, Transform, Load) pipeline that
collects electricity consumption data by country from Wikipedia, cleans and
transforms it, and stores the results in CSV and SQLite database formats.

The goal of the project is to demonstrate practical ETL concepts using Python
and common data engineering tools.

---

## Data Source

- Wikipedia (archived snapshot)
- Dataset: *List of countries by electricity consumption*

Archived version is used to ensure data stability and reproducibility.

---

## ETL Pipeline Overview

### 1. Extract
- Sends an HTTP request to the Wikipedia page
- Parses the main data table using BeautifulSoup
- Extracts raw string values (country, consumption, year)
- Skips aggregate rows (e.g. "World")

### 2. Transform
- Parses numeric values from strings
- Extracts valid year values using regular expressions
- Converts electricity consumption from GWh to MWh
- Removes rows with missing or invalid data

### 3. Load
- Saves the processed data to a CSV file
- Loads the data into a SQLite database table
- Executes sample SQL queries for basic analysis
