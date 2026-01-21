import pandas as pd
from textblob import TextBlob

def sentiment_summary():
    reviews = pd.read_csv("data/user_reviews.csv")

    def get_sentiment(text):
        if pd.isna(text):
            return "Neutral"
        polarity = TextBlob(text).sentiment.polarity
        if polarity > 0:
            return "Positive"
        elif polarity < 0:
            return "Negative"
        return "Neutral"

    reviews["Sentiment"] = reviews["Translated_Review"].apply(get_sentiment)

    return reviews["Sentiment"].value_counts().to_dict()
