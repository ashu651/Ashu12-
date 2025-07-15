import pandas as pd
import numpy as np
import praw
import tweepy
import requests
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import re
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Optional
import time
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor
import yaml

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    def __init__(self, config_path: str):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Initialize APIs
        self.reddit = self._init_reddit()
        self.twitter_api = self._init_twitter()
        self.news_api_key = self.config.get('news_api_key', '')
        
        # Initialize sentiment analyzers
        self.vader = SentimentIntensityAnalyzer()
        self.stop_words = set(stopwords.words('english'))
        
        # Crypto-specific keywords
        self.crypto_keywords = {
            'bitcoin': ['bitcoin', 'btc', 'satoshi'],
            'ethereum': ['ethereum', 'eth', 'ether'],
            'crypto': ['crypto', 'cryptocurrency', 'blockchain', 'defi', 'nft']
        }
    
    def _init_reddit(self) -> Optional[praw.Reddit]:
        """Initialize Reddit API"""
        try:
            return praw.Reddit(
                client_id=self.config.get('reddit_client_id', ''),
                client_secret=self.config.get('reddit_client_secret', ''),
                user_agent='CryptoSentimentBot/1.0'
            )
        except Exception as e:
            logger.error(f"Failed to initialize Reddit API: {e}")
            return None
    
    def _init_twitter(self) -> Optional[tweepy.API]:
        """Initialize Twitter API"""
        try:
            auth = tweepy.OAuthHandler(
                self.config.get('twitter_consumer_key', ''),
                self.config.get('twitter_consumer_secret', '')
            )
            auth.set_access_token(
                self.config.get('twitter_access_token', ''),
                self.config.get('twitter_access_secret', '')
            )
            return tweepy.API(auth, wait_on_rate_limit=True)
        except Exception as e:
            logger.error(f"Failed to initialize Twitter API: {e}")
            return None
    
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text"""
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)
        
        # Remove special characters and numbers
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespaces
        text = ' '.join(text.split())
        
        return text
    
    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment using multiple methods"""
        cleaned_text = self.clean_text(text)
        
        # VADER sentiment
        vader_scores = self.vader.polarity_scores(cleaned_text)
        
        # TextBlob sentiment
        blob = TextBlob(cleaned_text)
        textblob_polarity = blob.sentiment.polarity
        textblob_subjectivity = blob.sentiment.subjectivity
        
        # Combine scores
        compound_score = (vader_scores['compound'] + textblob_polarity) / 2
        
        # Determine overall sentiment
        if compound_score >= 0.05:
            sentiment = 'positive'
        elif compound_score <= -0.05:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        return {
            'sentiment': sentiment,
            'compound_score': compound_score,
            'vader_positive': vader_scores['pos'],
            'vader_negative': vader_scores['neg'],
            'vader_neutral': vader_scores['neu'],
            'vader_compound': vader_scores['compound'],
            'textblob_polarity': textblob_polarity,
            'textblob_subjectivity': textblob_subjectivity
        }
    
    def scrape_reddit_sentiment(self, subreddits: List[str] = None, limit: int = 100) -> pd.DataFrame:
        """Scrape sentiment from Reddit"""
        if not self.reddit:
            return pd.DataFrame()
        
        if subreddits is None:
            subreddits = ['cryptocurrency', 'bitcoin', 'ethereum', 'cryptomarkets', 'altcoin']
        
        all_posts = []
        
        for subreddit_name in subreddits:
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Get hot posts
                for post in subreddit.hot(limit=limit):
                    # Combine title and selftext
                    full_text = f"{post.title} {post.selftext}"
                    
                    # Analyze sentiment
                    sentiment_data = self.analyze_sentiment(full_text)
                    
                    post_data = {
                        'source': 'reddit',
                        'subreddit': subreddit_name,
                        'title': post.title,
                        'text': full_text,
                        'score': post.score,
                        'upvote_ratio': post.upvote_ratio,
                        'num_comments': post.num_comments,
                        'created_utc': datetime.fromtimestamp(post.created_utc),
                        'url': post.url,
                        **sentiment_data
                    }
                    
                    all_posts.append(post_data)
                
                # Add some delay to avoid rate limiting
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Error scraping subreddit {subreddit_name}: {e}")
                continue
        
        return pd.DataFrame(all_posts)
    
    def scrape_twitter_sentiment(self, keywords: List[str] = None, count: int = 100) -> pd.DataFrame:
        """Scrape sentiment from Twitter"""
        if not self.twitter_api:
            return pd.DataFrame()
        
        if keywords is None:
            keywords = ['bitcoin', 'ethereum', 'crypto', 'blockchain']
        
        all_tweets = []
        
        for keyword in keywords:
            try:
                tweets = tweepy.Cursor(
                    self.twitter_api.search_tweets,
                    q=f"{keyword} -filter:retweets",
                    lang="en",
                    tweet_mode="extended"
                ).items(count)
                
                for tweet in tweets:
                    # Analyze sentiment
                    sentiment_data = self.analyze_sentiment(tweet.full_text)
                    
                    tweet_data = {
                        'source': 'twitter',
                        'keyword': keyword,
                        'text': tweet.full_text,
                        'user': tweet.user.screen_name,
                        'followers_count': tweet.user.followers_count,
                        'retweet_count': tweet.retweet_count,
                        'favorite_count': tweet.favorite_count,
                        'created_at': tweet.created_at,
                        **sentiment_data
                    }
                    
                    all_tweets.append(tweet_data)
                
                # Add delay to avoid rate limiting
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Error scraping Twitter for keyword {keyword}: {e}")
                continue
        
        return pd.DataFrame(all_tweets)
    
    def scrape_news_sentiment(self, keywords: List[str] = None, days_back: int = 7) -> pd.DataFrame:
        """Scrape sentiment from news articles"""
        if not self.news_api_key:
            return pd.DataFrame()
        
        if keywords is None:
            keywords = ['bitcoin', 'ethereum', 'cryptocurrency']
        
        all_articles = []
        
        # Calculate date range
        from_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        for keyword in keywords:
            try:
                url = f"https://newsapi.org/v2/everything"
                params = {
                    'q': keyword,
                    'from': from_date,
                    'sortBy': 'publishedAt',
                    'apiKey': self.news_api_key,
                    'language': 'en',
                    'pageSize': 100
                }
                
                response = requests.get(url, params=params)
                data = response.json()
                
                if 'articles' in data:
                    for article in data['articles']:
                        # Combine title and description
                        full_text = f"{article['title']} {article['description']}"
                        
                        # Analyze sentiment
                        sentiment_data = self.analyze_sentiment(full_text)
                        
                        article_data = {
                            'source': 'news',
                            'keyword': keyword,
                            'title': article['title'],
                            'description': article['description'],
                            'text': full_text,
                            'source_name': article['source']['name'],
                            'author': article['author'],
                            'published_at': article['publishedAt'],
                            'url': article['url'],
                            **sentiment_data
                        }
                        
                        all_articles.append(article_data)
                
                # Add delay to avoid rate limiting
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Error scraping news for keyword {keyword}: {e}")
                continue
        
        return pd.DataFrame(all_articles)
    
    def calculate_sentiment_metrics(self, df: pd.DataFrame) -> Dict:
        """Calculate aggregated sentiment metrics"""
        if df.empty:
            return {}
        
        # Overall sentiment distribution
        sentiment_counts = df['sentiment'].value_counts()
        total_count = len(df)
        
        # Weighted sentiment (considering engagement)
        if 'score' in df.columns:  # Reddit
            weighted_sentiment = np.average(df['compound_score'], weights=df['score'])
        elif 'favorite_count' in df.columns:  # Twitter
            weighted_sentiment = np.average(df['compound_score'], weights=df['favorite_count'] + 1)
        else:
            weighted_sentiment = df['compound_score'].mean()
        
        # Sentiment momentum (recent vs older posts)
        if 'created_utc' in df.columns:
            df['created_utc'] = pd.to_datetime(df['created_utc'])
            recent_df = df[df['created_utc'] > df['created_utc'].quantile(0.5)]
            older_df = df[df['created_utc'] <= df['created_utc'].quantile(0.5)]
            
            sentiment_momentum = recent_df['compound_score'].mean() - older_df['compound_score'].mean()
        else:
            sentiment_momentum = 0
        
        # Sentiment volatility
        sentiment_volatility = df['compound_score'].std()
        
        return {
            'total_mentions': total_count,
            'positive_ratio': sentiment_counts.get('positive', 0) / total_count,
            'negative_ratio': sentiment_counts.get('negative', 0) / total_count,
            'neutral_ratio': sentiment_counts.get('neutral', 0) / total_count,
            'average_sentiment': df['compound_score'].mean(),
            'weighted_sentiment': weighted_sentiment,
            'sentiment_momentum': sentiment_momentum,
            'sentiment_volatility': sentiment_volatility,
            'bullish_signals': len(df[df['compound_score'] > 0.3]),
            'bearish_signals': len(df[df['compound_score'] < -0.3])
        }
    
    def get_fear_greed_index(self) -> Dict:
        """Get crypto fear and greed index"""
        try:
            url = "https://api.alternative.me/fng/"
            response = requests.get(url)
            data = response.json()
            
            if 'data' in data and len(data['data']) > 0:
                latest = data['data'][0]
                return {
                    'fear_greed_index': int(latest['value']),
                    'fear_greed_classification': latest['value_classification'],
                    'timestamp': datetime.fromtimestamp(int(latest['timestamp']))
                }
        except Exception as e:
            logger.error(f"Error fetching fear and greed index: {e}")
        
        return {}
    
    def run_sentiment_analysis(self) -> pd.DataFrame:
        """Run complete sentiment analysis pipeline"""
        logger.info("Starting sentiment analysis...")
        
        all_sentiment_data = []
        
        # Scrape Reddit
        reddit_data = self.scrape_reddit_sentiment()
        if not reddit_data.empty:
            all_sentiment_data.append(reddit_data)
        
        # Scrape Twitter
        twitter_data = self.scrape_twitter_sentiment()
        if not twitter_data.empty:
            all_sentiment_data.append(twitter_data)
        
        # Scrape News
        news_data = self.scrape_news_sentiment()
        if not news_data.empty:
            all_sentiment_data.append(news_data)
        
        # Combine all data
        if all_sentiment_data:
            combined_data = pd.concat(all_sentiment_data, ignore_index=True)
            
            # Calculate metrics
            metrics = self.calculate_sentiment_metrics(combined_data)
            
            # Add fear and greed index
            fear_greed = self.get_fear_greed_index()
            metrics.update(fear_greed)
            
            # Create summary dataframe
            summary_df = pd.DataFrame([{
                'date': datetime.now().date(),
                **metrics
            }])
            
            # Save data
            combined_data.to_csv("data/sentiment_raw.csv", index=False)
            summary_df.to_csv("data/sentiment_summary.csv", index=False)
            
            logger.info(f"Sentiment analysis completed. {len(combined_data)} records processed.")
            return summary_df
        
        else:
            logger.warning("No sentiment data collected")
            return pd.DataFrame()

if __name__ == "__main__":
    analyzer = SentimentAnalyzer("config/settings.yaml")
    sentiment_data = analyzer.run_sentiment_analysis()
    print(sentiment_data)