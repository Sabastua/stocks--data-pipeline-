import streamlit as st
import pandas as pd
import sqlite3
import plotly.graph_objects as go
import os
from src.analytics import get_analytics_report

# Layout Configuration
st.set_page_config(page_title="Stock Intelligence Dashboard", layout="wide")

# Paths
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
DB_PATH = os.path.join(DATA_DIR, 'stocks.db')

def load_data():
    if not os.path.exists(DB_PATH):
        st.error("Database not found. Please run the pipeline first.")
        return pd.DataFrame()
    
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT * FROM stock_prices"
    df = pd.read_sql(query, conn)
    conn.close()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

st.title("📈 Stock Intelligence Dashboard")
st.markdown("Developed by: Antigravity | Senior Data Engineer")

df = load_data()

if not df.empty:
    # Sidebar Filters
    symbols = df['symbol'].unique()
    selected_symbol = st.sidebar.selectbox("Select Stock Symbol", symbols)
    
    # Filter Data
    stock_df = df[df['symbol'] == selected_symbol].copy()
    stock_df = get_analytics_report(stock_df)
    
    # Metrics Row
    col1, col2, col3 = st.columns(3)
    latest = stock_df.iloc[-1]
    prev = stock_df.iloc[-2] if len(stock_df) > 1 else latest
    
    col1.metric("Current Price", f"${latest['close']:.2f}", f"{latest['close'] - prev['close']:.2f}")
    col2.metric("7d Moving Average", f"${latest['7d_MA']:.2f}" if not pd.isna(latest['7d_MA']) else "N/A")
    col3.metric("Volatility (7d Std Dev)", f"{latest['7d_Volatility']:.4f}" if not pd.isna(latest['7d_Volatility']) else "N/A")
    
    # Chart 1: Price and Moving Average
    st.subheader("Price Movement & 7-Day Moving Average")
    fig_price = go.Figure()
    fig_price.add_trace(go.Scatter(x=stock_df['timestamp'], y=stock_df['close'], name='Close Price', line=dict(color='royalblue', width=2)))
    fig_price.add_trace(go.Scatter(x=stock_df['timestamp'], y=stock_df['7d_MA'], name='7d Moving Average', line=dict(color='orange', width=2, dash='dash')))
    fig_price.update_layout(template="plotly_dark", xaxis_title="Date", yaxis_title="Price ($)")
    st.plotly_chart(fig_price, use_container_width=True)
    
    # Chart 2: Volatility
    st.subheader("Volatility Trend")
    fig_vol = go.Figure()
    fig_vol.add_trace(go.Bar(x=stock_df['timestamp'], y=stock_df['7d_Volatility'], name='7d Volatility', marker_color='crimson'))
    fig_vol.update_layout(template="plotly_dark", xaxis_title="Date", yaxis_title="Standard Deviation of Returns")
    st.plotly_chart(fig_vol, use_container_width=True)
    
    # Raw Data View
    if st.checkbox("Show Raw Data"):
        st.dataframe(stock_df)
else:
    st.info("Wait for the pipeline to fetch data or check your database.")
