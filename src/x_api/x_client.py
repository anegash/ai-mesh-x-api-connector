import tweepy
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class XAPIClient:
    """X (Twitter) API client wrapper using Tweepy"""
    
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        access_token: str,
        access_token_secret: str,
    ):
        """Initialize X API client with OAuth 1.0a credentials"""
        try:
            auth = tweepy.OAuthHandler(api_key, api_secret)
            auth.set_access_token(access_token, access_token_secret)
            
            # Initialize API v1.1 for some operations
            self.api_v1 = tweepy.API(auth, wait_on_rate_limit=True)
            
            # Initialize API v2 client
            self.client = tweepy.Client(
                consumer_key=api_key,
                consumer_secret=api_secret,
                access_token=access_token,
                access_token_secret=access_token_secret,
                wait_on_rate_limit=True
            )
            
            # Test authentication
            self.client.get_me()
            logger.info("X API client initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize X API client: {str(e)}")
            raise Exception(f"X API authentication failed: {str(e)}")
    
    def create_tweet(
        self, 
        text: str, 
        media_ids: Optional[List[str]] = None,
        reply_to_tweet_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new tweet"""
        try:
            response = self.client.create_tweet(
                text=text,
                media_ids=media_ids,
                in_reply_to_tweet_id=reply_to_tweet_id
            )
            
            # Get the full tweet data
            tweet = self.client.get_tweet(
                response.data['id'],
                tweet_fields=['created_at', 'author_id', 'public_metrics', 'edit_history_tweet_ids']
            )
            
            return {
                'tweet_id': str(tweet.data.id),
                'text': tweet.data.text,
                'created_at': tweet.data.created_at,
                'author_id': str(tweet.data.author_id),
                'public_metrics': tweet.data.public_metrics,
                'edit_history_tweet_ids': tweet.data.edit_history_tweet_ids
            }
            
        except Exception as e:
            logger.error(f"Failed to create tweet: {str(e)}")
            raise Exception(f"Failed to create tweet: {str(e)}")
    
    def get_user(self, user_id: Optional[str] = None, username: Optional[str] = None) -> Dict[str, Any]:
        """Get user information by ID or username"""
        try:
            if not user_id and not username:
                raise ValueError("Either user_id or username must be provided")
            
            user = self.client.get_user(
                id=user_id,
                username=username,
                user_fields=['description', 'public_metrics', 'verified', 'profile_image_url', 'created_at']
            )
            
            return {
                'id': str(user.data.id),
                'username': user.data.username,
                'name': user.data.name,
                'description': user.data.description,
                'followers_count': user.data.public_metrics['followers_count'],
                'following_count': user.data.public_metrics['following_count'],
                'tweet_count': user.data.public_metrics['tweet_count'],
                'verified': user.data.verified or False,
                'profile_image_url': user.data.profile_image_url,
                'created_at': user.data.created_at
            }
            
        except Exception as e:
            logger.error(f"Failed to get user: {str(e)}")
            raise Exception(f"Failed to get user: {str(e)}")
    
    def get_user_timeline(
        self,
        user_id: str,
        max_results: int = 10,
        exclude: Optional[List[str]] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get user timeline tweets"""
        try:
            tweets = self.client.get_users_tweets(
                id=user_id,
                max_results=min(max_results, 100),
                exclude=exclude,
                start_time=start_time,
                end_time=end_time,
                tweet_fields=['created_at', 'author_id', 'public_metrics', 'edit_history_tweet_ids']
            )
            
            if not tweets.data:
                return {'tweets': [], 'result_count': 0, 'next_token': None}
            
            tweet_list = []
            for tweet in tweets.data:
                tweet_list.append({
                    'tweet_id': str(tweet.id),
                    'text': tweet.text,
                    'created_at': tweet.created_at,
                    'author_id': str(tweet.author_id),
                    'public_metrics': tweet.public_metrics,
                    'edit_history_tweet_ids': tweet.edit_history_tweet_ids
                })
            
            return {
                'tweets': tweet_list,
                'result_count': len(tweet_list),
                'next_token': tweets.meta.get('next_token') if tweets.meta else None
            }
            
        except Exception as e:
            logger.error(f"Failed to get user timeline: {str(e)}")
            raise Exception(f"Failed to get user timeline: {str(e)}")
    
    def search_tweets(
        self,
        query: str,
        max_results: int = 10,
        sort_order: str = "relevancy",
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Search for tweets"""
        try:
            tweets = self.client.search_recent_tweets(
                query=query,
                max_results=min(max_results, 100),
                sort_order=sort_order,
                start_time=start_time,
                end_time=end_time,
                tweet_fields=['created_at', 'author_id', 'public_metrics', 'edit_history_tweet_ids']
            )
            
            if not tweets.data:
                return {'tweets': [], 'result_count': 0, 'next_token': None}
            
            tweet_list = []
            for tweet in tweets.data:
                tweet_list.append({
                    'tweet_id': str(tweet.id),
                    'text': tweet.text,
                    'created_at': tweet.created_at,
                    'author_id': str(tweet.author_id),
                    'public_metrics': tweet.public_metrics,
                    'edit_history_tweet_ids': tweet.edit_history_tweet_ids
                })
            
            return {
                'tweets': tweet_list,
                'result_count': len(tweet_list),
                'next_token': tweets.meta.get('next_token') if tweets.meta else None
            }
            
        except Exception as e:
            logger.error(f"Failed to search tweets: {str(e)}")
            raise Exception(f"Failed to search tweets: {str(e)}")
    
    def get_tweet(self, tweet_id: str) -> Dict[str, Any]:
        """Get a specific tweet by ID"""
        try:
            tweet = self.client.get_tweet(
                tweet_id,
                tweet_fields=['created_at', 'author_id', 'public_metrics', 'edit_history_tweet_ids']
            )
            
            return {
                'tweet_id': str(tweet.data.id),
                'text': tweet.data.text,
                'created_at': tweet.data.created_at,
                'author_id': str(tweet.data.author_id),
                'public_metrics': tweet.data.public_metrics,
                'edit_history_tweet_ids': tweet.data.edit_history_tweet_ids
            }
            
        except Exception as e:
            logger.error(f"Failed to get tweet: {str(e)}")
            raise Exception(f"Failed to get tweet: {str(e)}")