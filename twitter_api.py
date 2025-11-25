"""
Twitter API Client
Handles authentication and tweet fetching using Tweepy
"""

import tweepy
import pandas as pd
from datetime import datetime
import streamlit as st

class TwitterClient:
    """Client for interacting with Twitter API v2"""
    
    def __init__(self, bearer_token):
        """
        Initialize Twitter API client
        
        Args:
            bearer_token (str): Twitter API Bearer Token
        """
        self.client = tweepy.Client(bearer_token=bearer_token)
    
    def search_tweets(self, query, max_results=100):
        """
        Search for recent tweets based on query
        
        Args:
            query (str): Search query (e.g., "Python programming")
            max_results (int): Number of tweets to fetch (10-100)
        
        Returns:
            pd.DataFrame: DataFrame with tweet data
        """
        try:
            # Search recent tweets
            tweets = self.client.search_recent_tweets(
                query=query,
                max_results=min(max_results, 100),  # API limit is 100 per request
                tweet_fields=['created_at', 'public_metrics', 'lang'],
                expansions=['author_id'],
                user_fields=['username', 'name']
            )
            
            # Check if tweets were found
            if not tweets.data:
                return pd.DataFrame()
            
            # Extract tweet data
            tweet_data = []
            users = {user.id: user for user in tweets.includes.get('users', [])}
            
            for tweet in tweets.data:
                author = users.get(tweet.author_id)
                tweet_data.append({
                    'id': tweet.id,
                    'text': tweet.text,
                    'created_at': tweet.created_at,
                    'author_id': tweet.author_id,
                    'author_name': author.name if author else 'Unknown',
                    'author_username': author.username if author else 'Unknown',
                    'retweet_count': tweet.public_metrics['retweet_count'],
                    'like_count': tweet.public_metrics['like_count'],
                    'reply_count': tweet.public_metrics['reply_count'],
                    'language': tweet.lang
                })
            
            df = pd.DataFrame(tweet_data)
            return df
            
        except tweepy.errors.TweepyException as e:
            st.error(f"Twitter API Error: {str(e)}")
            return pd.DataFrame()
        except Exception as e:
            st.error(f"Error fetching tweets: {str(e)}")
            return pd.DataFrame()
    
    def get_user_tweets(self, username, max_results=100):
        """
        Get recent tweets from a specific user
        
        Args:
            username (str): Twitter username (without @)
            max_results (int): Number of tweets to fetch
        
        Returns:
            pd.DataFrame: DataFrame with tweet data
        """
        try:
            # Get user ID
            user = self.client.get_user(username=username)
            if not user.data:
                st.error(f"User @{username} not found")
                return pd.DataFrame()
            
            # Get user's tweets
            tweets = self.client.get_users_tweets(
                id=user.data.id,
                max_results=min(max_results, 100),
                tweet_fields=['created_at', 'public_metrics', 'lang']
            )
            
            if not tweets.data:
                return pd.DataFrame()
            
            # Extract tweet data
            tweet_data = []
            for tweet in tweets.data:
                tweet_data.append({
                    'id': tweet.id,
                    'text': tweet.text,
                    'created_at': tweet.created_at,
                    'author_id': user.data.id,
                    'author_name': user.data.name,
                    'author_username': user.data.username,
                    'retweet_count': tweet.public_metrics['retweet_count'],
                    'like_count': tweet.public_metrics['like_count'],
                    'reply_count': tweet.public_metrics['reply_count'],
                    'language': tweet.lang
                })
            
            df = pd.DataFrame(tweet_data)
            return df
            
        except tweepy.errors.TweepyException as e:
            st.error(f"Twitter API Error: {str(e)}")
            return pd.DataFrame()
        except Exception as e:
            st.error(f"Error fetching tweets: {str(e)}")
            return pd.DataFrame()


def get_twitter_client():
    """
    Get Twitter client using credentials from Streamlit secrets
    
    Returns:
        TwitterClient: Initialized Twitter client
    """
    try:
        bearer_token = st.secrets["TWITTER_BEARER_TOKEN"]
        return TwitterClient(bearer_token)
    except KeyError:
        st.error("Twitter Bearer Token not found in secrets!")
        st.info("Please add TWITTER_BEARER_TOKEN to .streamlit/secrets.toml")
        return None
    except Exception as e:
        st.error(f"Error initializing Twitter client: {str(e)}")
        return None