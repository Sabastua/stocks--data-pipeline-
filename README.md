# Stock Intelligence Pipeline & Dashboard

An end-to-end Data Engineering and Data Science project to fetch, process, and visualize stock market intelligence for AAPL, TSLA, and NVDA.

## Architecture

This project follows the **Medallion Architecture**:

1.  **Bronze Layer (Raw)**: Raw JSON data fetched from Alpha Vantage API is stored in `data/raw/`.
2.  **Silver Layer (Cleansing)**: Data is cleaned, typed, and structured using Pandas.
3.  **Gold Layer (Persistence)**: Cleaned data is loaded into a SQLite database (`data/stocks.db`) with optimized indices for time-series analysis.

## Key Features

- **ETL Pipeline**: Automated extraction, transformation, and loading.
- **Analytics**: 7-day Moving Average and Volatility (7d Std Dev) calculations.
- **Interactive Dashboard**: Streamlit interface with Plotly visualizations for price trends and risk metrics.
- **Automation**: GitHub Actions workflow for daily data synchronization.

## Setup Instructions

### 1. Prerequisites
- Python 3.8+
- Alpha Vantage API Key ([Get one here](https://www.alphavantage.co/support/#api-key))

### 2. Installation
```bash
pip install -r requirements.txt
```

### 3. Environment Config
Create a `.env` file in the root directory:
```env
ALPHA_VANTAGE_API_KEY=your_key_here
```

### 4. Running the Pipeline
```bash
python src/pipeline.py
```

### 5. Launch the Dashboard
```bash
streamlit run app.py
```

## Project Structure

```text
.
├── .github/workflows/
│   └── daily_sync.yml      # GitHub Actions automation
├── src/
│   ├── pipeline.py         # ETL logic (Bronze/Silver/Gold)
│   └── analytics.py        # DS logic (MA, Volatility)
├── data/
│   ├── raw/                # Bronze JSON files
│   └── stocks.db           # Gold SQLite DB
├── app.py                  # Streamlit Dashboard
├── requirements.txt        # Dependencies
└── README.md               # Documentation
```
