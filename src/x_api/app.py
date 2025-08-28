from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging
from typing import Optional

from .config import settings
from .auth import verify_mesh_token, get_x_credentials, XCredentials
from .x_client import XAPIClient
from .models import (
    TweetRequest, TweetResponse,
    UserRequest, UserResponse, 
    TimelineRequest, TimelineResponse,
    SearchRequest, SearchResponse,
    StandardResponse
)

# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level.upper()))
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="X/Twitter API microservice connector for AI Mesh platform",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "service": settings.app_name,
        "version": settings.version
    }


@app.post("/tweets", response_model=TweetResponse)
async def create_tweet(
    request: TweetRequest,
    _: str = Depends(verify_mesh_token),
) -> TweetResponse:
    """Create a new tweet"""
    try:
        x_client = XAPIClient(
            request.credentials.api_key,
            request.credentials.api_secret,
            request.credentials.access_token,
            request.credentials.access_token_secret,
        )
        
        result = x_client.create_tweet(
            text=request.text,
            media_ids=request.media_ids,
            reply_to_tweet_id=request.reply_to_tweet_id
        )
        
        return TweetResponse(**result)
        
    except Exception as e:
        logger.error(f"Error creating tweet: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tweets/{tweet_id}", response_model=TweetResponse)
async def get_tweet(
    tweet_id: str,
    _: str = Depends(verify_mesh_token),
    creds: XCredentials = Depends(get_x_credentials)
) -> TweetResponse:
    """Get a specific tweet by ID"""
    try:
        x_client = XAPIClient(
            creds.api_key,
            creds.api_secret,
            creds.access_token,
            creds.access_token_secret,
        )
        
        result = x_client.get_tweet(tweet_id)
        return TweetResponse(**result)
        
    except Exception as e:
        logger.error(f"Error getting tweet {tweet_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/users/lookup", response_model=UserResponse)
async def get_user(
    request: UserRequest,
    _: str = Depends(verify_mesh_token),
) -> UserResponse:
    """Get user information by ID or username"""
    try:
        if not request.user_id and not request.username:
            raise HTTPException(
                status_code=400, 
                detail="Either user_id or username must be provided"
            )
        
        x_client = XAPIClient(
            request.credentials.api_key,
            request.credentials.api_secret,
            request.credentials.access_token,
            request.credentials.access_token_secret,
        )
        
        result = x_client.get_user(
            user_id=request.user_id,
            username=request.username
        )
        
        return UserResponse(**result)
        
    except Exception as e:
        logger.error(f"Error getting user: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: str,
    _: str = Depends(verify_mesh_token),
    creds: XCredentials = Depends(get_x_credentials)
) -> UserResponse:
    """Get user information by ID (header-based auth)"""
    try:
        x_client = XAPIClient(
            creds.api_key,
            creds.api_secret,
            creds.access_token,
            creds.access_token_secret,
        )
        
        result = x_client.get_user(user_id=user_id)
        return UserResponse(**result)
        
    except Exception as e:
        logger.error(f"Error getting user {user_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/users/timeline", response_model=TimelineResponse)
async def get_user_timeline(
    request: TimelineRequest,
    _: str = Depends(verify_mesh_token),
) -> TimelineResponse:
    """Get user timeline tweets"""
    try:
        x_client = XAPIClient(
            request.credentials.api_key,
            request.credentials.api_secret,
            request.credentials.access_token,
            request.credentials.access_token_secret,
        )
        
        result = x_client.get_user_timeline(
            user_id=request.user_id,
            max_results=request.max_results,
            exclude=request.exclude,
            start_time=request.start_time,
            end_time=request.end_time
        )
        
        # Convert the result to match our response model
        tweets = [TweetResponse(**tweet) for tweet in result['tweets']]
        return TimelineResponse(
            tweets=tweets,
            next_token=result.get('next_token'),
            result_count=result['result_count']
        )
        
    except Exception as e:
        logger.error(f"Error getting timeline for user {request.user_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/search/tweets", response_model=SearchResponse)
async def search_tweets(
    request: SearchRequest,
    _: str = Depends(verify_mesh_token),
) -> SearchResponse:
    """Search for tweets"""
    try:
        x_client = XAPIClient(
            request.credentials.api_key,
            request.credentials.api_secret,
            request.credentials.access_token,
            request.credentials.access_token_secret,
        )
        
        result = x_client.search_tweets(
            query=request.query,
            max_results=request.max_results,
            sort_order=request.sort_order,
            start_time=request.start_time,
            end_time=request.end_time
        )
        
        # Convert the result to match our response model
        tweets = [TweetResponse(**tweet) for tweet in result['tweets']]
        return SearchResponse(
            tweets=tweets,
            next_token=result.get('next_token'),
            result_count=result['result_count']
        )
        
    except Exception as e:
        logger.error(f"Error searching tweets: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/search/tweets", response_model=SearchResponse)
async def search_tweets_get(
    query: str,
    max_results: int = 10,
    sort_order: Optional[str] = "relevancy",
    _: str = Depends(verify_mesh_token),
    creds: XCredentials = Depends(get_x_credentials)
) -> SearchResponse:
    """Search for tweets (GET endpoint with header-based auth)"""
    try:
        x_client = XAPIClient(
            creds.api_key,
            creds.api_secret,
            creds.access_token,
            creds.access_token_secret,
        )
        
        result = x_client.search_tweets(
            query=query,
            max_results=max_results,
            sort_order=sort_order
        )
        
        # Convert the result to match our response model
        tweets = [TweetResponse(**tweet) for tweet in result['tweets']]
        return SearchResponse(
            tweets=tweets,
            next_token=result.get('next_token'),
            result_count=result['result_count']
        )
        
    except Exception as e:
        logger.error(f"Error searching tweets: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)