import pandas as pd
import numpy as np

def calculate_moving_average(df, window=7):
    """Calculate moving average for the 'close' price."""
    df[f'{window}d_MA'] = df['close'].rolling(window=window).mean()
    return df

def calculate_volatility(df, window=7):
    """Calculate volatility as the rolling standard deviation of daily returns."""
    # Daily returns = (Price_today - Price_yesterday) / Price_yesterday
    df['daily_return'] = df['close'].pct_change()
    df[f'{window}d_Volatility'] = df['daily_return'].rolling(window=window).std()
    return df

def get_analytics_report(df):
    """Apply all analytics transformations."""
    df = df.sort_values('timestamp')
    df = calculate_moving_average(df)
    df = calculate_volatility(df)
    return df
