"""
Database Module
Handles SQLite database operations for storing tweets
"""

import sqlite3
import pandas as pd
from datetime import datetime
import os


TWEET_COLUMNS = [
    'id',
    'text',
    'created_at',
    'author_id',
    'author_name',
    'author_username',
    'retweet_count',
    'like_count',
    'reply_count',
    'language',
    'sentiment_compound',
    'sentiment_positive',
    'sentiment_negative',
    'sentiment_neutral',
    'sentiment_label',
    'search_query',
    'fetched_at',
]


class TweetDatabase:
    """SQLite database for storing and retrieving tweets"""
    
    def __init__(self, db_path='data/tweets.db'):
        """
        Initialize database connection
        
        Args:
            db_path (str): Path to SQLite database file
        """
        # Create data directory if it doesn't exist
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        """Create necessary tables if they don't exist"""
        cursor = self.conn.cursor()
        
        # Create tweets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tweets (
                id INTEGER PRIMARY KEY,
                text TEXT NOT NULL,
                created_at TIMESTAMP,
                author_id INTEGER,
                author_name TEXT,
                author_username TEXT,
                retweet_count INTEGER,
                like_count INTEGER,
                reply_count INTEGER,
                language TEXT,
                sentiment_compound REAL,
                sentiment_positive REAL,
                sentiment_negative REAL,
                sentiment_neutral REAL,
                sentiment_label TEXT,
                search_query TEXT,
                fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def save_tweets(self, df, search_query):
        """
        Save tweets to database
        
        Args:
            df (pd.DataFrame): DataFrame with tweet data
            search_query (str): The search query used to fetch tweets
        
        Returns:
            int: Number of tweets saved
        """
        if df.empty:
            return 0
        
        # Add search query and fetch timestamp
        df = df.copy()
        df['search_query'] = search_query
        df['fetched_at'] = datetime.now()
        
        placeholders = ', '.join('?' for _ in TWEET_COLUMNS)
        update_columns = [column for column in TWEET_COLUMNS if column != 'id']
        assignments = ', '.join(
            f'{column} = excluded.{column}'
            for column in update_columns
        )
        rows = [
            tuple(_sqlite_value(value) for value in row)
            for row in df[TWEET_COLUMNS].itertuples(index=False, name=None)
        ]

        self.conn.executemany(
            f'''
                INSERT INTO tweets ({', '.join(TWEET_COLUMNS)})
                VALUES ({placeholders})
                ON CONFLICT(id) DO UPDATE SET {assignments}
            ''',
            rows,
        )
        self.conn.commit()

        return len(df)
    
    def get_tweets_by_query(self, search_query, limit=None):
        """
        Retrieve tweets by search query
        
        Args:
            search_query (str): Search query to filter by
            limit (int): Maximum number of tweets to return
        
        Returns:
            pd.DataFrame: DataFrame with tweet data
        """
        query = '''
            SELECT * FROM tweets 
            WHERE search_query = ? 
            ORDER BY created_at DESC
        '''
        
        if limit:
            query += f' LIMIT {limit}'
        
        df = pd.read_sql_query(query, self.conn, params=(search_query,))
        return df
    
    def get_all_tweets(self, limit=None):
        """
        Retrieve all tweets from database
        
        Args:
            limit (int): Maximum number of tweets to return
        
        Returns:
            pd.DataFrame: DataFrame with all tweets
        """
        query = 'SELECT * FROM tweets ORDER BY created_at DESC'
        
        if limit:
            query += f' LIMIT {limit}'
        
        df = pd.read_sql_query(query, self.conn)
        return df
    
    def get_unique_queries(self):
        """
        Get list of unique search queries in database
        
        Returns:
            list: List of unique search queries
        """
        cursor = self.conn.cursor()
        cursor.execute('SELECT DISTINCT search_query FROM tweets')
        queries = [row[0] for row in cursor.fetchall()]
        return queries
    
    def delete_tweets_by_query(self, search_query):
        """
        Delete all tweets for a specific search query
        
        Args:
            search_query (str): Search query to delete
        
        Returns:
            int: Number of tweets deleted
        """
        cursor = self.conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM tweets WHERE search_query = ?', (search_query,))
        count = cursor.fetchone()[0]
        
        cursor.execute('DELETE FROM tweets WHERE search_query = ?', (search_query,))
        self.conn.commit()
        
        return count
    
    def clear_all_tweets(self):
        """
        Delete all tweets from database
        
        Returns:
            int: Number of tweets deleted
        """
        cursor = self.conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM tweets')
        count = cursor.fetchone()[0]
        
        cursor.execute('DELETE FROM tweets')
        self.conn.commit()
        
        return count
    
    def get_database_stats(self):
        """
        Get statistics about the database
        
        Returns:
            dict: Database statistics
        """
        cursor = self.conn.cursor()
        
        # Total tweets
        cursor.execute('SELECT COUNT(*) FROM tweets')
        total_tweets = cursor.fetchone()[0]
        
        # Unique queries
        cursor.execute('SELECT COUNT(DISTINCT search_query) FROM tweets')
        unique_queries = cursor.fetchone()[0]
        
        # Sentiment distribution
        cursor.execute('''
            SELECT sentiment_label, COUNT(*) 
            FROM tweets 
            GROUP BY sentiment_label
        ''')
        sentiment_dist = dict(cursor.fetchall())
        
        # Date range
        cursor.execute('SELECT MIN(created_at), MAX(created_at) FROM tweets')
        date_range = cursor.fetchone()
        
        return {
            'total_tweets': total_tweets,
            'unique_queries': unique_queries,
            'sentiment_distribution': sentiment_dist,
            'oldest_tweet': date_range[0],
            'newest_tweet': date_range[1]
        }
    
    def close(self):
        """Close database connection"""
        self.conn.close()


def _sqlite_value(value):
    if pd.isna(value):
        return None
    if isinstance(value, (datetime, pd.Timestamp)):
        return value.isoformat()
    if hasattr(value, 'item'):
        return value.item()
    return value


# Test the database
if __name__ == "__main__":
    # Create test database
    db = TweetDatabase('data/test_tweets.db')
    
    # Create sample data
    test_data = pd.DataFrame({
        'id': [1, 2, 3],
        'text': ['I love Python!', 'This is terrible', 'Okay day'],
        'created_at': [datetime.now()] * 3,
        'author_id': [123, 456, 789],
        'author_name': ['User1', 'User2', 'User3'],
        'author_username': ['user1', 'user2', 'user3'],
        'retweet_count': [5, 2, 8],
        'like_count': [20, 5, 15],
        'reply_count': [3, 1, 4],
        'language': ['en', 'en', 'en'],
        'sentiment_compound': [0.8, -0.6, 0.1],
        'sentiment_positive': [0.8, 0.0, 0.3],
        'sentiment_negative': [0.0, 0.7, 0.0],
        'sentiment_neutral': [0.2, 0.3, 0.7],
        'sentiment_label': ['Positive', 'Negative', 'Neutral']
    })
    
    # Test save
    print("Testing Database Operations:\n")
    saved = db.save_tweets(test_data, 'Python')
    print(f"✅ Saved {saved} tweets")
    
    # Test retrieve
    retrieved = db.get_tweets_by_query('Python')
    print(f"✅ Retrieved {len(retrieved)} tweets")
    
    # Test stats
    stats = db.get_database_stats()
    print(f"\n📊 Database Stats:")
    print(f"   Total tweets: {stats['total_tweets']}")
    print(f"   Unique queries: {stats['unique_queries']}")
    print(f"   Sentiment distribution: {stats['sentiment_distribution']}")
    
    # Clean up
    db.close()
    print("\n✅ Database test completed!")
