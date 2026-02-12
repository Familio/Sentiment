import tweepy
import finnhub
import pandas as pd
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import nltk

# Initialize NLTK for local social media sentiment analysis
nltk.download('vader_lexicon', quiet=True)

class MarketSentimentApp:
    def __init__(self, x_bearer_token, finnhub_key):
        # X/Twitter Setup
        self.x_client = tweepy.Client(bearer_token=x_bearer_token)
        
        # Finnhub Setup (Stocks & News)
        self.fh_client = finnhub.Client(api_key=finnhub_key)
        
        # Sentiment Analyzer for Social Media
        self.sia = SentimentIntensityAnalyzer()

    def get_social_highlights(self, query, count=5):
        """Fetches tweets and analyzes sentiment locally."""
        # Query for $CASHTAG or keyword
        tweets = self.x_client.search_recent_tweets(
            query=f"{query} -is:retweet lang:en", 
            max_results=20,
            tweet_fields=['public_metrics', 'created_at']
        )
        
        highlights = []
        if tweets.data:
            for tweet in tweets.data:
                score = self.sia.polarity_scores(tweet.text)['compound']
                sentiment_type = "Bullish" if score > 0.05 else "Bearish" if score < -0.05 else "Neutral"
                
                highlights.append({
                    'source': 'X (Twitter)',
                    'text': tweet.text[:150] + "...",
                    'score': score,
                    'type': sentiment_type
                })
        return highlights

    def get_news_highlights(self, symbol, count=5):
        """Fetches actual news articles from Finnhub."""
        # Get news for the last 7 days
        news = self.fh_client.company_news(symbol, _from="2026-02-05", to="2026-02-12")
        
        news_highlights = []
        for article in news[:10]: # Look at first 10
            # Finnhub provides headlines; we check sentiment of the headline
            score = self.sia.polarity_scores(article['headline'])['compound']
            news_highlights.append({
                'source': article['source'],
                'text': article['headline'],
                'url': article['url'],
                'score': score,
                'type': "Bullish" if score > 0 else "Bearish"
            })
        return news_highlights

    def analyze(self, symbol):
        print(f"--- Analyzing Sentiment for {symbol} ---")
        
        # 1. Get Sentiment Metrics from Finnhub API
        # (This uses their proprietary aggregate model)
        fh_sentiment = self.fh_client.news_sentiment(symbol)
        
        # 2. Get Social and News Highlights
        social_data = self.get_social_highlights(f"${symbol}")
        news_data = self.get_news_highlights(symbol)
        
        # 3. Combine and Sort for "Top 10" (5 Bullish, 5 Bearish)
        all_data = social_data + news_data
        bullish = [item for item in all_data if item['type'] == "Bullish"][:5]
        bearish = [item for item in all_data if item['type'] == "Bearish"][:5]
        
        # Display Results
        print(f"Overall Bullish Percent: {fh_sentiment.get('sentiment', {}).get('bullishPercent', 0)*100}%")
        
        print("\n--- TOP BULLISH HIGHLIGHTS ---")
        for i, item in enumerate(bullish, 1):
            print(f"{i}. [{item['source']}] {item['text']}")
            
        print("\n--- TOP BEARISH HIGHLIGHTS ---")
        for i, item in enumerate(bearish, 1):
            print(f"{i}. [{item['source']}] {item['text']}")

# --- Usage ---
# Replace with your actual API keys
X_BEARER = "YOUR_X_BEARER_TOKEN"
FINNHUB_KEY = "YOUR_FINNHUB_API_KEY"

app = MarketSentimentApp(X_BEARER, FINNHUB_KEY)
app.analyze("TSLA") # Example for Tesla
