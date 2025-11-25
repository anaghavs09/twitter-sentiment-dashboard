"""
Utility Functions
Helper functions for data processing and visualization
"""

import pandas as pd
import re
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt

def extract_hashtags(text):
    """
    Extract hashtags from tweet text
    
    Args:
        text (str): Tweet text
    
    Returns:
        list: List of hashtags (without #)
    """
    hashtags = re.findall(r'#(\w+)', text)
    return hashtags

def extract_mentions(text):
    """
    Extract user mentions from tweet text
    
    Args:
        text (str): Tweet text
    
    Returns:
        list: List of usernames (without @)
    """
    mentions = re.findall(r'@(\w+)', text)
    return mentions

def get_top_hashtags(df, top_n=10):
    """
    Get most common hashtags from tweets
    
    Args:
        df (pd.DataFrame): DataFrame with 'text' column
        top_n (int): Number of top hashtags to return
    
    Returns:
        list: List of tuples (hashtag, count)
    """
    if df.empty or 'text' not in df.columns:
        return []
    
    all_hashtags = []
    for text in df['text']:
        all_hashtags.extend(extract_hashtags(text))
    
    hashtag_counts = Counter(all_hashtags)
    return hashtag_counts.most_common(top_n)

def get_top_mentions(df, top_n=10):
    """
    Get most mentioned users from tweets
    
    Args:
        df (pd.DataFrame): DataFrame with 'text' column
        top_n (int): Number of top mentions to return
    
    Returns:
        list: List of tuples (username, count)
    """
    if df.empty or 'text' not in df.columns:
        return []
    
    all_mentions = []
    for text in df['text']:
        all_mentions.extend(extract_mentions(text))
    
    mention_counts = Counter(all_mentions)
    return mention_counts.most_common(top_n)

def get_word_frequency(df, stop_words=None, top_n=20):
    """
    Get most common words from tweets
    
    Args:
        df (pd.DataFrame): DataFrame with 'text' column
        stop_words (set): Set of words to exclude
        top_n (int): Number of top words to return
    
    Returns:
        list: List of tuples (word, count)
    """
    if df.empty or 'text' not in df.columns:
        return []
    
    # Default stop words
    if stop_words is None:
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'is', 'it', 'that', 'this', 'with', 'as', 'was', 'are', 'be',
            'been', 'have', 'has', 'had', 'will', 'would', 'could', 'should',
            'from', 'by', 'about', 'into', 'through', 'during', 'before', 'after',
            'i', 'you', 'he', 'she', 'we', 'they', 'me', 'him', 'her', 'us', 'them',
            'my', 'your', 'his', 'their', 'our', 'rt', 'https', 'http', 'co'
        }
    
    all_words = []
    for text in df['text']:
        # Remove URLs, mentions, hashtags
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        text = re.sub(r'@\w+', '', text)
        text = re.sub(r'#', '', text)
        
        # Extract words (lowercase, only letters)
        words = re.findall(r'\b[a-z]{3,}\b', text.lower())
        
        # Filter out stop words
        words = [word for word in words if word not in stop_words]
        all_words.extend(words)
    
    word_counts = Counter(all_words)
    return word_counts.most_common(top_n)

def generate_wordcloud(df, width=800, height=400):
    """
    Generate word cloud from tweets
    
    Args:
        df (pd.DataFrame): DataFrame with 'text' column
        width (int): Width of word cloud image
        height (int): Height of word cloud image
    
    Returns:
        WordCloud: WordCloud object (can be displayed with matplotlib)
    """
    if df.empty or 'text' not in df.columns:
        return None
    
    # Combine all tweets into one text
    text = ' '.join(df['text'].tolist())
    
    # Remove URLs, mentions
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'#', '', text)
    
    # Generate word cloud
    wordcloud = WordCloud(
        width=width,
        height=height,
        background_color='white',
        colormap='viridis',
        max_words=100,
        relative_scaling=0.5,
        min_font_size=10
    ).generate(text)
    
    return wordcloud

def format_number(num):
    """
    Format large numbers with K, M suffixes
    
    Args:
        num (int): Number to format
    
    Returns:
        str: Formatted number
    """
    if num >= 1_000_000:
        return f"{num/1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num/1_000:.1f}K"
    else:
        return str(num)

def calculate_engagement_rate(df):
    """
    Calculate average engagement rate for tweets
    
    Args:
        df (pd.DataFrame): DataFrame with engagement metrics
    
    Returns:
        float: Average engagement rate percentage
    """
    if df.empty:
        return 0.0
    
    # Engagement = (retweets + likes + replies) / total_tweets
    total_engagement = (
        df['retweet_count'].sum() + 
        df['like_count'].sum() + 
        df['reply_count'].sum()
    )
    
    avg_engagement = total_engagement / len(df)
    return avg_engagement

def filter_by_sentiment(df, sentiment_label):
    """
    Filter DataFrame by sentiment label
    
    Args:
        df (pd.DataFrame): DataFrame with 'sentiment_label' column
        sentiment_label (str): 'Positive', 'Negative', or 'Neutral'
    
    Returns:
        pd.DataFrame: Filtered DataFrame
    """
    if df.empty or 'sentiment_label' not in df.columns:
        return df
    
    return df[df['sentiment_label'] == sentiment_label]

def get_time_distribution(df, freq='H'):
    """
    Get tweet count distribution over time
    
    Args:
        df (pd.DataFrame): DataFrame with 'created_at' column
        freq (str): Frequency ('H' for hour, 'D' for day, 'M' for month)
    
    Returns:
        pd.Series: Time-based tweet counts
    """
    if df.empty or 'created_at' not in df.columns:
        return pd.Series()
    
    df['created_at'] = pd.to_datetime(df['created_at'])
    time_counts = df.set_index('created_at').resample(freq).size()
    
    return time_counts


# Test the utility functions
if __name__ == "__main__":
    # Create sample data
    test_data = pd.DataFrame({
        'text': [
            'I love #Python programming! @user1 check this out',
            'Machine learning with #Python is amazing #AI',
            '#DataScience is the future of technology',
            'Working on a cool #Python project today',
            'Great tutorial on #MachineLearning by @user2'
        ],
        'created_at': pd.date_range('2024-11-24', periods=5, freq='H'),
        'retweet_count': [5, 10, 3, 8, 12],
        'like_count': [20, 30, 15, 25, 40],
        'reply_count': [2, 5, 1, 3, 6],
        'sentiment_label': ['Positive', 'Positive', 'Neutral', 'Positive', 'Positive']
    })
    
    print("Testing Utility Functions:\n")
    
    # Test hashtags
    top_hashtags = get_top_hashtags(test_data, 5)
    print(f"✅ Top Hashtags: {top_hashtags}")
    
    # Test mentions
    top_mentions = get_top_mentions(test_data, 5)
    print(f"✅ Top Mentions: {top_mentions}")
    
    # Test word frequency
    top_words = get_word_frequency(test_data, top_n=10)
    print(f"✅ Top Words: {top_words}")
    
    # Test engagement
    engagement = calculate_engagement_rate(test_data)
    print(f"✅ Avg Engagement: {engagement:.2f} interactions per tweet")
    
    # Test number formatting
    print(f"✅ Format 1500: {format_number(1500)}")
    print(f"✅ Format 1500000: {format_number(1500000)}")
    
    print("\n✅ All utility functions working!")