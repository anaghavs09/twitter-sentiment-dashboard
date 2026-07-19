"""
Twitter Sentiment Analysis Dashboard
Main Streamlit application
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import matplotlib.pyplot as plt

# Import our custom modules
from twitter_api import get_twitter_client
from sentiment_analyzer import SentimentAnalyzer
from database import TweetDatabase
from csv_import import normalize_tweet_csv
from utils import (
    get_top_hashtags, 
    get_top_mentions, 
    generate_wordcloud,
    format_number,
    calculate_engagement_rate,
    filter_by_sentiment
)

# Page configuration
st.set_page_config(
    page_title="Twitter Sentiment Dashboard",
    page_icon="🐦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
if 'tweets_df' not in st.session_state:
    st.session_state.tweets_df = pd.DataFrame()
if 'analysis_done' not in st.session_state:
    st.session_state.analysis_done = False
if 'source_label' not in st.session_state:
    st.session_state.source_label = "twitter-search"

# Initialize components
@st.cache_resource
def init_components():
    """Initialize all components (cached for performance)"""
    sentiment_analyzer = SentimentAnalyzer()
    database = TweetDatabase()
    return sentiment_analyzer, database

@st.cache_resource
def init_twitter_client():
    """Initialize Twitter API client only when live search is selected"""
    return get_twitter_client()

sentiment_analyzer, database = init_components()

# Title and description
st.title("🐦 Real-Time Twitter Sentiment Dashboard")
st.markdown("Analyze sentiment, trends, and engagement from Twitter in real-time!")

# Sidebar for search and filters
with st.sidebar:
    st.header("⚙️ Search Settings")

    data_source = st.radio(
        "Data source:",
        options=["Twitter API", "CSV Upload"],
        horizontal=True,
        help="Use live API search or analyze an exported tweet CSV"
    )

    search_query = ""
    num_tweets = 50
    uploaded_csv = None
    csv_label = ""

    if data_source == "Twitter API":
        # Search query input
        search_query = st.text_input(
            "Enter search topic:",
            placeholder="e.g., Python, Tesla, ChatGPT",
            help="Search for tweets containing this keyword or phrase"
        )

        # Number of tweets to fetch
        num_tweets = st.slider(
            "Number of tweets:",
            min_value=10,
            max_value=100,
            value=50,
            step=10,
            help="More tweets = better analysis but slower"
        )

        # Search button
        search_button = st.button("🔍 Search & Analyze", type="primary", use_container_width=True)
    else:
        uploaded_csv = st.file_uploader(
            "Upload tweet CSV:",
            type=["csv"],
            help="Accepts exports with text, tweet_text, full_text, or content columns"
        )
        csv_label = st.text_input(
            "Dataset label:",
            value="uploaded-tweets",
            help="Saved with imported rows for later database lookups"
        )
        search_button = st.button("📤 Import & Analyze", type="primary", use_container_width=True)
    
    st.divider()
    
    # Filters (only show if analysis is done)
    if st.session_state.analysis_done:
        st.header("🔧 Filters")
        
        sentiment_filter = st.multiselect(
            "Filter by sentiment:",
            options=['Positive', 'Neutral', 'Negative'],
            default=['Positive', 'Neutral', 'Negative']
        )
        
        min_likes = st.number_input(
            "Minimum likes:",
            min_value=0,
            value=0,
            help="Show only tweets with at least this many likes"
        )

# Main content area
if search_button and data_source == "Twitter API" and search_query:
    twitter_client = init_twitter_client()

    if twitter_client is None:
        st.error("❌ Twitter client not initialized. Please check your Bearer Token in .streamlit/secrets.toml")
    else:
        with st.spinner(f"🔍 Searching for tweets about '{search_query}'..."):
            # Fetch tweets
            tweets_df = twitter_client.search_tweets(search_query, num_tweets)
            
            if tweets_df.empty:
                st.warning(f"No tweets found for '{search_query}'. Try a different search term!")
            else:
                st.success(f"✅ Found {len(tweets_df)} tweets!")
                
                # Analyze sentiment
                with st.spinner("🧠 Analyzing sentiment..."):
                    tweets_df = sentiment_analyzer.analyze_tweets(tweets_df)
                    st.session_state.tweets_df = tweets_df
                    st.session_state.analysis_done = True
                    st.session_state.source_label = search_query
                
                # Save to database
                saved_count = database.save_tweets(tweets_df, search_query)
                st.success(f"💾 Saved {saved_count} tweets to database")
elif search_button and data_source == "CSV Upload":
    if uploaded_csv is None:
        st.error("Please upload a CSV file first.")
    else:
        with st.spinner("Importing and analyzing CSV tweets..."):
            try:
                tweets_df = normalize_tweet_csv(uploaded_csv)
            except ValueError as error:
                st.error(str(error))
                tweets_df = pd.DataFrame()

            if tweets_df.empty:
                st.warning("No tweet text rows found in the uploaded CSV.")
            else:
                tweets_df = sentiment_analyzer.analyze_tweets(tweets_df)
                st.session_state.tweets_df = tweets_df
                st.session_state.analysis_done = True
                st.session_state.source_label = csv_label or "uploaded-tweets"

                saved_count = database.save_tweets(tweets_df, st.session_state.source_label)
                st.success(f"Imported, analyzed, and saved {saved_count} tweets.")

# Display results if analysis is done
if st.session_state.analysis_done and not st.session_state.tweets_df.empty:
    df = st.session_state.tweets_df.copy()
    
    # Apply filters
    if 'sentiment_filter' in locals():
        df = df[df['sentiment_label'].isin(sentiment_filter)]
    if 'min_likes' in locals():
        df = df[df['like_count'] >= min_likes]
    
    # === METRICS ROW ===
    st.header("📊 Overview Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Tweets",
            value=len(df)
        )
    
    with col2:
        avg_engagement = calculate_engagement_rate(df)
        st.metric(
            label="Avg Engagement",
            value=f"{avg_engagement:.1f}"
        )
    
    with col3:
        positive_pct = (df['sentiment_label'] == 'Positive').sum() / len(df) * 100
        st.metric(
            label="Positive %",
            value=f"{positive_pct:.1f}%"
        )
    
    with col4:
        total_likes = df['like_count'].sum()
        st.metric(
            label="Total Likes",
            value=format_number(total_likes)
        )
    
    st.divider()
    
    # === SENTIMENT DISTRIBUTION ===
    st.header("😊 Sentiment Distribution")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Pie chart
        sentiment_counts = df['sentiment_label'].value_counts()
        
        fig_pie = px.pie(
            values=sentiment_counts.values,
            names=sentiment_counts.index,
            title="Sentiment Breakdown",
            color=sentiment_counts.index,
            color_discrete_map={
                'Positive': '#00CC96',
                'Neutral': '#FFA15A',
                'Negative': '#EF553B'
            },
            hole=0.4
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Bar chart
        fig_bar = px.bar(
            x=sentiment_counts.index,
            y=sentiment_counts.values,
            title="Sentiment Counts",
            labels={'x': 'Sentiment', 'y': 'Count'},
            color=sentiment_counts.index,
            color_discrete_map={
                'Positive': '#00CC96',
                'Neutral': '#FFA15A',
                'Negative': '#EF553B'
            }
        )
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)
    
    st.divider()
    
    # === SENTIMENT OVER TIME ===
    st.header("📈 Sentiment Over Time")
    
    # Prepare time series data
    df_time = df.copy()
    df_time['created_at'] = pd.to_datetime(df_time['created_at'])
    df_time = df_time.sort_values('created_at')
    
    fig_time = px.scatter(
        df_time,
        x='created_at',
        y='sentiment_compound',
        color='sentiment_label',
        title="Sentiment Score Timeline",
        labels={
            'created_at': 'Time',
            'sentiment_compound': 'Sentiment Score',
            'sentiment_label': 'Sentiment'
        },
        color_discrete_map={
            'Positive': '#00CC96',
            'Neutral': '#FFA15A',
            'Negative': '#EF553B'
        },
        hover_data=['text', 'author_username']
    )
    
    # Add horizontal lines for sentiment thresholds
    fig_time.add_hline(y=0.05, line_dash="dash", line_color="gray", opacity=0.5)
    fig_time.add_hline(y=-0.05, line_dash="dash", line_color="gray", opacity=0.5)
    
    st.plotly_chart(fig_time, use_container_width=True)
    
    st.divider()
    
    # === WORD CLOUD ===
    st.header("☁️ Most Common Words")
    
    wordcloud = generate_wordcloud(df)
    
    if wordcloud:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        st.pyplot(fig)
    else:
        st.info("Not enough text data to generate word cloud")
    
    st.divider()
    
    # === TOP HASHTAGS AND MENTIONS ===
    st.header("🏷️ Top Hashtags & Mentions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Popular Hashtags")
        top_hashtags = get_top_hashtags(df, 10)
        
        if top_hashtags:
            hashtag_df = pd.DataFrame(top_hashtags, columns=['Hashtag', 'Count'])
            
            fig_hashtags = px.bar(
                hashtag_df,
                x='Count',
                y='Hashtag',
                orientation='h',
                title="Top 10 Hashtags",
                color='Count',
                color_continuous_scale='Viridis'
            )
            st.plotly_chart(fig_hashtags, use_container_width=True)
        else:
            st.info("No hashtags found in tweets")
    
    with col2:
        st.subheader("Most Mentioned Users")
        top_mentions = get_top_mentions(df, 10)
        
        if top_mentions:
            mentions_df = pd.DataFrame(top_mentions, columns=['User', 'Count'])
            
            fig_mentions = px.bar(
                mentions_df,
                x='Count',
                y='User',
                orientation='h',
                title="Top 10 Mentions",
                color='Count',
                color_continuous_scale='Blues'
            )
            st.plotly_chart(fig_mentions, use_container_width=True)
        else:
            st.info("No mentions found in tweets")
    
    st.divider()
    
    # === ENGAGEMENT ANALYSIS ===
    st.header("💬 Engagement Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Top tweets by likes
        st.subheader("🔥 Most Liked Tweets")
        top_liked = df.nlargest(5, 'like_count')[['text', 'author_username', 'like_count', 'sentiment_label']]
        
        for idx, row in top_liked.iterrows():
            sentiment_emoji = {'Positive': '😊', 'Neutral': '😐', 'Negative': '😠'}
            st.markdown(f"""
            **@{row['author_username']}** {sentiment_emoji.get(row['sentiment_label'], '')}  
            {row['text'][:200]}...  
            ❤️ {format_number(row['like_count'])} likes
            """)
            st.divider()
    
    with col2:
        # Top tweets by retweets
        st.subheader("🔄 Most Retweeted")
        top_retweeted = df.nlargest(5, 'retweet_count')[['text', 'author_username', 'retweet_count', 'sentiment_label']]
        
        for idx, row in top_retweeted.iterrows():
            sentiment_emoji = {'Positive': '😊', 'Neutral': '😐', 'Negative': '😠'}
            st.markdown(f"""
            **@{row['author_username']}** {sentiment_emoji.get(row['sentiment_label'], '')}  
            {row['text'][:200]}...  
            🔄 {format_number(row['retweet_count'])} retweets
            """)
            st.divider()
    
    st.divider()
    
    # === RAW DATA ===
    st.header("📄 Raw Tweet Data")
    
    # Display controls
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write(f"Showing {len(df)} tweets")
    with col2:
        if st.button("📥 Download CSV"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download",
                data=csv,
                file_name=f"tweets_{st.session_state.source_label}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    # Display dataframe
    display_columns = ['author_username', 'text', 'created_at', 'sentiment_label', 
                      'sentiment_compound', 'like_count', 'retweet_count']
    
    st.dataframe(
        df[display_columns].style.background_gradient(
            subset=['sentiment_compound'],
            cmap='RdYlGn',
            vmin=-1,
            vmax=1
        ),
        use_container_width=True,
        height=400
    )

else:
    # Welcome screen
    st.info("👈 Enter a search topic in the sidebar to get started!")
    
    st.markdown("""
    ### How to use this dashboard:
    
    1. **Enter a search topic** in the sidebar (e.g., "Python programming", "Tesla", "AI")
    2. **Choose number of tweets** to analyze (10-100)
    3. **Click 'Search & Analyze'** to fetch and analyze tweets
    4. **Explore the results** with interactive visualizations!
    
    ### What you'll see:
    - 📊 Overview metrics (engagement, sentiment breakdown)
    - 😊 Sentiment distribution (pie chart, bar chart)
    - 📈 Sentiment timeline (how sentiment changes over time)
    - ☁️ Word cloud (most common words)
    - 🏷️ Top hashtags and mentions
    - 💬 Most liked and retweeted tweets
    - 📄 Raw data table (downloadable as CSV)
    """)

# Footer
st.divider()
st.markdown("Built with ❤️ using Streamlit, Tweepy, and VADER | Data from Twitter API v2")
