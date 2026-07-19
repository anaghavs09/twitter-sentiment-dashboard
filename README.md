# 🐦 Twitter Sentiment Analysis Dashboard

Real-time sentiment analysis dashboard for Twitter data using Python, Streamlit, and VADER sentiment analysis.

![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40.0-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🎯 Features

- **Real-time Tweet Analysis**: Fetch and analyze recent tweets using Twitter API v2
- **Sentiment Analysis**: VADER sentiment analysis optimized for social media text
- **Interactive Visualizations**: 
  - Sentiment distribution (pie & bar charts)
  - Sentiment timeline
  - Word clouds
  - Top hashtags and mentions
  - Engagement metrics
- **Data Storage**: SQLite database for historical analysis
- **CSV Import**: Analyze exported tweet datasets without live API access
- **Export Functionality**: Download results as CSV
- **Responsive UI**: Built with Streamlit for a modern web interface

## 🛠️ Tech Stack

- **Python 3.12+**
- **Streamlit** - Web framework
- **Tweepy** - Twitter API client
- **VADER Sentiment** - Sentiment analysis
- **Plotly** - Interactive visualizations
- **Pandas** - Data manipulation
- **SQLite** - Local database
- **WordCloud** - Text visualization

## 📁 Project Structure
```
twitter-sentiment-dashboard/
├── app.py                      # Main Streamlit application
├── app_demo.py                 # Demo version with sample data
├── twitter_api.py              # Twitter API client
├── sentiment_analyzer.py       # VADER sentiment analysis
├── database.py                 # SQLite database operations
├── utils.py                    # Helper functions
├── requirements.txt            # Python dependencies
├── .streamlit/
│   ├── config.toml            # Streamlit configuration
│   └── secrets.toml           # API keys (not in repo)
├── data/                      # SQLite database (not in repo)
└── README.md
```

## 🚀 Installation

### Prerequisites

- Python 3.12 or higher
- Twitter API Bearer Token ([Get one here](https://developer.twitter.com/en/portal/dashboard))

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/twitter-sentiment-dashboard.git
cd twitter-sentiment-dashboard
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Twitter API credentials**

Create `.streamlit/secrets.toml`:
```toml
TWITTER_BEARER_TOKEN = "your_bearer_token_here"
```

5. **Run the application**
```bash
# Real Twitter data (requires API access)
streamlit run app.py

# Demo mode (sample data)
streamlit run app_demo.py
```

## 📖 Usage

1. Enter a search topic in the sidebar (e.g., "Python", "AI", "Tesla")
2. Select number of tweets to analyze (10-100)
3. Click "Search & Analyze"
4. Explore interactive visualizations and insights!

### CSV Import

Use **CSV Upload** in the sidebar to analyze reviewed tweet exports from
TweetClaw, Xquik, or another source without configuring a Twitter API bearer
token. The importer accepts common column names such as `text`, `tweet_text`,
`full_text`, `content`, `created_at`, `username`, `like_count`,
`retweet_count`, and `reply_count`.

Generate compatible exports with [Xquik](https://github.com/Xquik-dev/x-twitter-scraper).

Xquik is an independent third-party service. Not affiliated with X Corp. "Twitter" and "X" are trademarks of X Corp.

## 🎓 Key Learnings

This project demonstrates:

- **API Integration**: Twitter API v2 with OAuth 2.0 Bearer Token authentication
- **NLP**: Sentiment analysis using VADER (Valence Aware Dictionary and sEntiment Reasoner)
- **Data Engineering**: ETL pipeline (Extract from API → Transform with sentiment analysis → Load to database)
- **Data Visualization**: Interactive charts with Plotly
- **Web Development**: Full-stack dashboard with Streamlit
- **Database Management**: SQLite for data persistence
- **Error Handling**: Rate limiting, API errors, empty results

## 🔮 Future Enhancements

- [ ] Add historical trend analysis
- [ ] Implement user authentication
- [ ] Add comparison between multiple topics
- [ ] Export reports as PDF
- [ ] Add real-time streaming (WebSocket)
- [ ] Integrate more sentiment models (TextBlob, transformers)
- [ ] Add language detection and multi-language support

## 📝 License

MIT License - feel free to use this project for learning!
