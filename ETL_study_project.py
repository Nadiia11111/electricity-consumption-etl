import pandas as pd
from bs4 import BeautifulSoup
import requests
import sqlite3
from datetime import datetime
import re

pd.set_option("display.float_format", "{:,.2f}".format)

url_consumption = "https://web.archive.org/web/20230908091635/https://en.wikipedia.org/wiki/List_of_countries_by_electricity_consumption"
headers_consuption = ["Country", "Consumption_(GWh)", "Year"]

def log_progress(message):
    ''' This function logs the mentioned message of a given stage of the
    code execution to a log file. Function returns nothing'''
    format = "%Y-%b-%d-%H:%M:%S"
    now = datetime.now()
    timestamp = now.strftime(format)
    with open("code_log.txt", "a") as f:
        f.write(f"{message} : {timestamp}\n")
        
def parse_year(text):
    year = re.search(r"(19|20)\d{2}", text)
    if not year:
        raise ValueError(f"Year not found in: {text}")
    return int(year.group())

def parse_number(text):
    num = re.search(r"-?\d[\d,]*\.?\d*", text)
    if not num:
        raise ValueError(f"Number not found in: {text}")
    return float(num.group().replace(",", ""))
        
def extract(url, table_headers):
    ''' This function aims to extract the required
    information from the website and save it to a data frame. The
    function returns the data frame for further processing. '''
    try:
        request = requests.get(url, timeout=20)
        request.raise_for_status()
        page = request.text
    except requests.exceptions.RequestException as e:
        print(f"Failed to extract page {url}: {e}")
        raise
    
    lxml_soup = BeautifulSoup(page, "lxml")
    tabels = lxml_soup.find_all("table", class_="wikitable")
    rows = tabels[0].find("tbody").find_all("tr")
    
    data_dict = []
    for row in rows:
        col = row.find_all("td")
        if len(col) >= 3:
            country = col[1].get_text(" ", strip=True)
            if country.lower() == "world":
                continue
            total_twh = col[2].get_text(" ", strip=True)
            year = col[3].get_text(" ", strip=True)

            data_dict.append({
                table_headers[0]: country,
                table_headers[1]: total_twh,
                table_headers[2]: year
            })

    df = pd.DataFrame(data_dict, columns=table_headers)
    return df

def transform(df):
    ''' This function converts raw string values to numeric types, extracts
    valid year values, derives additional consumption units, and removes
    incomplete records. '''
    df = df.copy()
    df["Consumption_(GWh)"] = df["Consumption_(GWh)"].apply(parse_number)
    df["Year"] = df["Year"].apply(parse_year)
    df["Consumption_(MWh)"] = df["Consumption_(GWh)"] * 1000
    df = df.dropna()

    return df

def load_to_csv(df, output_path="./Electricity_consumption.csv"):
    ''' This function saves the final data frame as a CSV file in
    the provided path. Function returns nothing.'''
    df.to_csv(output_path, index=False)

def load_to_db(df, conn, table_name="e_consumption"):
    ''' This function saves the final dataframe as a database table
    with the provided name. Function returns nothing.'''
    df.to_sql(table_name, conn, if_exists="replace", index=False)

def quaries(statement, conn):
    ''' This function runs the stated query on the database table and
    prints the output on the terminal. Function returns nothing. '''
    print(statement)
    quary_output = pd.read_sql(statement, conn)
    print(quary_output)

if __name__ == "__main__":
    log_progress("ETL Job Started. Initiating ETL process") 
    data = extract(url_consumption, headers_consuption)
    log_progress("Data extraction complete")

    log_progress("Initiating Transformation process")
    transformed_df = transform(data)
    print(transformed_df)
    log_progress("Data transformation complete")

    log_progress("Initiating loading to csv process")
    load_to_csv(transformed_df)
    log_progress("Data saved to CSV file")

    log_progress("Initiating loading to Database process")
    connection = sqlite3.connect("./Electricity_consumption.db")
    load_to_db(transformed_df, connection)
    log_progress("Data saved to Database")

    log_progress("Running the query")
    quaries_list = [f"SELECT * FROM e_consumption",
            f"SELECT AVG('Consumption_(GWh)') FROM e_consumption",
            f"SELECT Country from e_consumption LIMIT 10"]

    for statement in quaries_list:
        quaries(statement, connection)
        
    connection.close()
    log_progress("Process Complete.")

    
    