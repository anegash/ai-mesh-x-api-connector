from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Union
from datetime import datetime
from enum import Enum


class XCredentials(BaseModel):
    api_key: str = Field(..., description="X API Key")
    api_secret: str = Field(..., description="X API Secret")
    access_token: str = Field(..., description="X Access Token")
    access_token_secret: str = Field(..., description="X Access Token Secret")


class TweetRequest(BaseModel):
    text: str = Field(..., max_length=280, description="Tweet text content")
    media_ids: Optional[List[str]] = Field(None, description="List of media IDs to attach")
    reply_to_tweet_id: Optional[str] = Field(None, description="ID of tweet to reply to")
    poll: Optional[Dict[str, Any]] = Field(None, description="Poll configuration")
    credentials: XCredentials = Field(..., description="X API credentials")


class TweetResponse(BaseModel):
    tweet_id: str
    text: str
    created_at: datetime
    author_id: str
    public_metrics: Optional[Dict[str, int]] = None
    edit_history_tweet_ids: Optional[List[str]] = None


class UserRequest(BaseModel):
    user_id: Optional[str] = Field(None, description="User ID to fetch")
    username: Optional[str] = Field(None, description="Username to fetch") 
    credentials: XCredentials = Field(..., description="X API credentials")


class UserResponse(BaseModel):
    id: str
    username: str
    name: str
    description: Optional[str] = None
    followers_count: int
    following_count: int
    tweet_count: int
    verified: bool
    profile_image_url: Optional[str] = None
    created_at: Optional[datetime] = None


class TimelineRequest(BaseModel):
    user_id: str = Field(..., description="User ID to get timeline for")
    max_results: int = Field(10, ge=1, le=100, description="Maximum number of tweets to return")
    exclude: Optional[List[str]] = Field(None, description="Types of tweets to exclude")
    start_time: Optional[datetime] = Field(None, description="Start time for tweet search")
    end_time: Optional[datetime] = Field(None, description="End time for tweet search")
    credentials: XCredentials = Field(..., description="X API credentials")


class TimelineResponse(BaseModel):
    tweets: List[TweetResponse]
    next_token: Optional[str] = None
    result_count: int


class SearchRequest(BaseModel):
    query: str = Field(..., max_length=512, description="Search query")
    max_results: int = Field(10, ge=1, le=100, description="Maximum number of tweets to return")
    sort_order: Optional[str] = Field("relevancy", description="Sort order: relevancy or recency")
    start_time: Optional[datetime] = Field(None, description="Start time for search")
    end_time: Optional[datetime] = Field(None, description="End time for search")
    credentials: XCredentials = Field(..., description="X API credentials")


class SearchResponse(BaseModel):
    tweets: List[TweetResponse]
    next_token: Optional[str] = None
    result_count: int


class StandardResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    data: Optional[Union[Dict[str, Any], List[Dict[str, Any]]]] = None
    error: Optional[str] = None