"""
Sentiment Analysis Module
Uses VADER (Valence Aware Dictionary and sentiment Reasoner)
Specialized for social media text like tweets
"""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import pandas as pd
import re

class SentimentAnalyzer:
    """Analyze sentiment of tweets using VADER"""
    
    def __init__(self):
        """Initialize VADER sentiment analyzer"""
        self.analyzer = SentimentIntensityAnalyzer()
    
    def clean_text(self, text):
        """
        Clean tweet text for better analysis
        
        Args:
            text (str): Raw tweet text
        
        Returns:
            str: Cleaned text
        """
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove user mentions (@username)
        text = re.sub(r'@\w+', '', text)
        
        # Remove hashtags (but keep the text)
        text = re.sub(r'#', '', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def analyze_sentiment(self, text):
        """
        Analyze sentiment of a single text
        
        Args:
            text (str): Text to analyze
        
        Returns:
            dict: Sentiment scores and label
        """
        # Clean the text
        cleaned_text = self.clean_text(text)
        
        # Get sentiment scores from VADER
        scores = self.analyzer.polarity_scores(cleaned_text)
        
        # Determine sentiment label based on compound score
        compound = scores['compound']
        
        if compound >= 0.05:
            label = 'Positive'
        elif compound <= -0.05:
            label = 'Negative'
        else:
            label = 'Neutral'
        
        return {
            'compound': compound,      # Overall sentiment (-1 to 1)
            'positive': scores['pos'], # Positive score (0 to 1)
            'negative': scores['neg'], # Negative score (0 to 1)
            'neutral': scores['neu'],  # Neutral score (0 to 1)
            'label': label             # Sentiment category
        }
    
    def analyze_tweets(self, df):
        """
        Analyze sentiment for all tweets in a DataFrame
        
        Args:
            df (pd.DataFrame): DataFrame with 'text' column
        
        Returns:
            pd.DataFrame: DataFrame with added sentiment columns
        """
        if df.empty:
            return df
        
        # Analyze each tweet
        sentiments = df['text'].apply(self.analyze_sentiment)
        
        # Extract sentiment data into separate columns
        df['sentiment_compound'] = sentiments.apply(lambda x: x['compound'])
        df['sentiment_positive'] = sentiments.apply(lambda x: x['positive'])
        df['sentiment_negative'] = sentiments.apply(lambda x: x['negative'])
        df['sentiment_neutral'] = sentiments.apply(lambda x: x['neutral'])
        df['sentiment_label'] = sentiments.apply(lambda x: x['label'])
        
        return df
    
    def get_sentiment_summary(self, df):
        """
        Get summary statistics of sentiment analysis
        
        Args:
            df (pd.DataFrame): DataFrame with sentiment columns
        
        Returns:
            dict: Summary statistics
        """
        if df.empty or 'sentiment_label' not in df.columns:
            return {}
        
        # Count sentiments
        sentiment_counts = df['sentiment_label'].value_counts().to_dict()
        
        # Calculate percentages
        total = len(df)
        sentiment_percentages = {
            label: (count / total) * 100 
            for label, count in sentiment_counts.items()
        }
        
        # Average scores
        avg_compound = df['sentiment_compound'].mean()
        avg_positive = df['sentiment_positive'].mean()
        avg_negative = df['sentiment_negative'].mean()
        avg_neutral = df['sentiment_neutral'].mean()
        
        return {
            'counts': sentiment_counts,
            'percentages': sentiment_percentages,
            'total_tweets': total,
            'average_compound': avg_compound,
            'average_positive': avg_positive,
            'average_negative': avg_negative,
            'average_neutral': avg_neutral,
            'most_positive': df.loc[df['sentiment_compound'].idxmax(), 'text'] if total > 0 else None,
            'most_negative': df.loc[df['sentiment_compound'].idxmin(), 'text'] if total > 0 else None
        }


# Example usage and testing
if __name__ == "__main__":
    # Test the sentiment analyzer
    analyzer = SentimentAnalyzer()
    
    # Test individual texts
    test_texts = [
        "I love Python! It's amazing! 😊",
        "This is terrible and I hate it 😠",
        "The weather is okay today",
        "Python programming is fun and exciting!",
        "I'm so frustrated with this bug 😤"
    ]
    
    print("Testing Sentiment Analysis:\n")
    for text in test_texts:
        result = analyzer.analyze_sentiment(text)
        print(f"Text: {text}")
        print(f"Sentiment: {result['label']}")
        print(f"Compound Score: {result['compound']:.3f}")
        print("-" * 50)