# scripts/visualizer.py

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def visualize_data(filepath="data/historical_gold_data.csv"):
    """
    Reads the collected gold data and creates an interactive visualization.
    """
    print("Loading data for visualization...")
    try:
        df = pd.read_csv(filepath, index_col=0, parse_dates=True)
    except FileNotFoundError:
        print(f"❌ ERROR: The data file was not found at {filepath}")
        print("➡️ Please run 'historical_collector.py' first to generate the data.")
        return

    # --- 1. Data Preparation ---
    # Create a new column for "news intensity" by counting the headlines.
    # We split the 'headline' string by our separator ' | ' and count the items.
    df['news_count'] = df['headline'].apply(lambda x: 0 if x == "No News" else len(x.split(' | ')))
    
    print("Data loaded. Generating the chart...")

    # --- 2. Create the Figure ---
    # We are creating a figure with 3 rows, and the x-axis is shared between them.
    fig = make_subplots(
        rows=3, cols=1, 
        shared_xaxes=True, 
        vertical_spacing=0.05,
        row_heights=[0.6, 0.2, 0.2] # Give the price chart the most space
    )

    # --- 3. Add the Traces (the actual charts) ---
    # Row 1: The Candlestick Price Chart
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name="Gold Price"
    ), row=1, col=1)

    # Row 2: The Volume Bar Chart
    fig.add_trace(go.Bar(
        x=df.index, 
        y=df['Volume'],
        name="Volume",
        marker_color='rgba(84, 137, 219, 0.6)'
    ), row=2, col=1)

    # Row 3: The News Count Bar Chart
    fig.add_trace(go.Bar(
        x=df.index, 
        y=df['news_count'],
        name="News Count",
        marker_color='rgba(232, 119, 72, 0.6)'
    ), row=3, col=1)
    
    # --- 4. Final Touches & Layout ---
    fig.update_layout(
        title_text="Gold Price, Volume, and News Intensity (Last 30 Days)",
        xaxis_title="Date",
        yaxis_title="Price (USD)",
        xaxis_rangeslider_visible=False, # Hide the bottom slider for a cleaner look
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    # Update y-axis titles for each subplot
    fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    fig.update_yaxes(title_text="News Count", row=3, col=1)
    
    print("✅ Chart generated successfully! Opening in your browser...")
    fig.show()

if __name__ == "__main__":
    visualize_data()