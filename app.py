import streamlit as st
import plotly.graph_objects as go
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import nltk

# Download NLTK data
nltk.download('vader_lexicon', quiet=True)
sia = SentimentIntensityAnalyzer()

st.set_page_config(page_title="Market Sentiment Pro", layout="wide")

# --- UI Header ---
st.title("📈 Crypto & Stock Sentiment Dashboard")
symbol = st.text_input("Enter Ticker (e.g., BTC, TSLA, SOL):", "BTC").upper()

# Mock Data Function (Replace this with your API fetching logic from the previous step)
def get_mock_data(symbol):
    # This is where you'd call your X and Finnhub APIs
    # For now, we simulate a score of 0.65 (Bullish)
    return 0.65, [
        {"text": f"{symbol} breaking resistance! 🚀", "type": "Bullish"},
        {"text": "Institutional buying increasing.", "type": "Bullish"},
    ], [
        {"text": f"Regulatory concerns for {symbol} surface.", "type": "Bearish"},
        {"text": "Volume is dropping on the daily chart.", "type": "Bearish"},
    ]

if symbol:
    score, bullish_news, bearish_news = get_mock_data(symbol)

    # --- Sentiment Gauge ---
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = score * 100,
        title = {'text': "Sentiment Score (Fear vs Greed)"},
        gauge = {
            'axis': {'range': [-100, 100]},
            'bar': {'color': "black"},
            'steps': [
                {'range': [-100, -20], 'color': "red"},
                {'range': [-20, 20], 'color': "gray"},
                {'range':  [20, 100], 'color': "green"}],
        }
    ))
    st.plotly_chart(fig, use_container_width=True)

    # --- Highlights Layout ---
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🟢 Bullish Highlights")
        for item in bullish_news:
            st.success(item['text'])

    with col2:
        st.subheader("🔴 Bearish Highlights")
        for item in bearish_news:
            st.error(item['text'])
