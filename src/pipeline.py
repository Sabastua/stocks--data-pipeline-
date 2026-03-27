import os
import json
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import create_engine

# Load environment variables
load_dotenv()

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
SYMBOLS = ['AAPL', 'TSLA', 'NVDA']
BASE_URL = "https://www.alphavantage.co/query"
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
RAW_DIR = os.path.join(DATA_DIR, 'raw')
DB_PATH = os.path.join(DATA_DIR, 'stocks.db')

def fetch_bronze_data(symbol):
    """Fetch raw JSON daily stock data from Alpha Vantage."""
    print(f"Fetching Bronze data for {symbol}...")
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "apikey": API_KEY,
        "outputsize": "compact"  # Last 100 data points
    }
    response = requests.get(BASE_URL, params=params)
    if response.status_code != 200:
        print(f"Error fetching data for {symbol}: {response.status_code}")
        return None
    
    data = response.json()
    if "Time Series (Daily)" not in data:
        print(f"Error in data for {symbol}: {data.get('Note', 'Unknown error')}")
        return None
        
    # Save as raw JSON
    os.makedirs(RAW_DIR, exist_ok=True)
    filename = os.path.join(RAW_DIR, f"{symbol}_raw.json")
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)
    
    return data

def process_silver_data(raw_data, symbol):
    """Clean and transform the data using Pandas."""
    print(f"Processing Silver data for {symbol}...")
    time_series = raw_data.get("Time Series (Daily)", {})
    
    df = pd.DataFrame.from_dict(time_series, orient='index')
    df.index = pd.to_datetime(df.index)
    df = df.astype(float)
    
    # Rename columns
    df.columns = ['open', 'high', 'low', 'close', 'volume']
    
    # Sort by index
    df = df.sort_index()
    
    # Add symbol
    df['symbol'] = symbol
    df['timestamp'] = df.index
    
    # Reset index and rearrange columns
    df = df.reset_index(drop=True)
    df = df[['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']]
    
    return df

def load_gold_data(df):
    """Load cleaned data into SQLite database."""
    print(f"Loading Gold data into database...")
    engine = create_engine(f"sqlite:///{DB_PATH}")
    
    # Ensure indexing for time-series analysis
    df.to_sql('stock_prices', con=engine, if_exists='append', index=False)
    
    # Check for duplicates and keep unique values (based on symbol and timestamp)
    with engine.connect() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS temp_prices AS SELECT DISTINCT * FROM stock_prices")
        conn.execute("DROP TABLE stock_prices")
        conn.execute("ALTER TABLE temp_prices RENAME TO stock_prices")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_stock_time ON stock_prices(symbol, timestamp)")

def run_pipeline():
    if not API_KEY or API_KEY == "your_api_key_here":
        print("API Key not found in .env file. Please update it.")
        return

    all_data = []
    for symbol in SYMBOLS:
        raw_data = fetch_bronze_data(symbol)
        if raw_data:
            silver_df = process_silver_data(raw_data, symbol)
            all_data.append(silver_df)
    
    if all_data:
        master_df = pd.concat(all_data, ignore_index=True)
        load_gold_data(master_df)
        print("Pipeline execution completed successfully.")
    else:
        print("No data collected in this run.")

if __name__ == "__main__":
    run_pipeline()
