import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from src.x_api.app import app
from src.x_api.models import XCredentials


@pytest.fixture
def client():
    """Test client fixture"""
    return TestClient(app)


@pytest.fixture
def mock_settings():
    """Mock settings fixture"""
    with patch('src.x_api.config.settings') as mock:
        mock.mesh_bearer_secret = "test_secret"
        mock.app_name = "X API Connector"
        mock.version = "0.1.0"
        mock.debug = True
        yield mock


@pytest.fixture
def auth_headers():
    """Authentication headers fixture"""
    return {
        "Authorization": "Bearer test_secret",
        "X-API-Key": "test_api_key",
        "X-API-Secret": "test_api_secret", 
        "X-Access-Token": "test_access_token",
        "X-Access-Token-Secret": "test_access_token_secret"
    }


@pytest.fixture
def sample_credentials():
    """Sample X credentials fixture"""
    return XCredentials(
        api_key="test_api_key",
        api_secret="test_api_secret",
        access_token="test_access_token",
        access_token_secret="test_access_token_secret"
    )


class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check(self, client, mock_settings):
        """Test health endpoint returns correct status"""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "X API Connector"
        assert data["version"] == "0.1.0"


class TestAuthentication:
    """Test authentication mechanisms"""
    
    def test_missing_bearer_token(self, client, mock_settings):
        """Test that missing bearer token returns 403"""
        response = client.get("/users/12345")
        assert response.status_code == 403
    
    def test_invalid_bearer_token(self, client, mock_settings):
        """Test that invalid bearer token returns 403"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/users/12345", headers=headers)
        assert response.status_code == 403
    
    def test_missing_x_credentials(self, client, mock_settings):
        """Test that missing X credentials returns 422"""
        headers = {"Authorization": "Bearer test_secret"}
        response = client.get("/users/12345", headers=headers)
        assert response.status_code == 422


class TestTweetEndpoints:
    """Test tweet-related endpoints"""
    
    @patch('src.x_api.app.XAPIClient')
    def test_create_tweet_success(self, mock_client_class, client, mock_settings, sample_credentials):
        """Test successful tweet creation"""
        # Setup mock
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.create_tweet.return_value = {
            'tweet_id': '12345',
            'text': 'Hello world!',
            'created_at': '2023-01-01T00:00:00Z',
            'author_id': '67890',
            'public_metrics': {'like_count': 0, 'retweet_count': 0},
            'edit_history_tweet_ids': ['12345']
        }
        
        # Make request
        headers = {"Authorization": "Bearer test_secret"}
        payload = {
            "text": "Hello world!",
            "credentials": sample_credentials.dict()
        }
        
        response = client.post("/tweets", json=payload, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["tweet_id"] == "12345"
        assert data["text"] == "Hello world!"
        
        # Verify client was called correctly
        mock_client_class.assert_called_once_with(
            "test_api_key", "test_api_secret", "test_access_token", "test_access_token_secret"
        )
        mock_client.create_tweet.assert_called_once_with(
            text="Hello world!", media_ids=None, reply_to_tweet_id=None
        )
    
    @patch('src.x_api.app.XAPIClient')
    def test_create_tweet_api_error(self, mock_client_class, client, mock_settings, sample_credentials):
        """Test tweet creation with API error"""
        # Setup mock to raise exception
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.create_tweet.side_effect = Exception("API Error")
        
        headers = {"Authorization": "Bearer test_secret"}
        payload = {
            "text": "Hello world!",
            "credentials": sample_credentials.dict()
        }
        
        response = client.post("/tweets", json=payload, headers=headers)
        
        assert response.status_code == 500
        assert "API Error" in response.json()["detail"]
    
    @patch('src.x_api.app.XAPIClient')
    def test_get_tweet_success(self, mock_client_class, client, mock_settings, auth_headers):
        """Test successful tweet retrieval"""
        # Setup mock
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.get_tweet.return_value = {
            'tweet_id': '12345',
            'text': 'Hello world!',
            'created_at': '2023-01-01T00:00:00Z',
            'author_id': '67890',
            'public_metrics': {'like_count': 5, 'retweet_count': 2},
            'edit_history_tweet_ids': ['12345']
        }
        
        response = client.get("/tweets/12345", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["tweet_id"] == "12345"
        assert data["text"] == "Hello world!"
        
        mock_client.get_tweet.assert_called_once_with("12345")


class TestUserEndpoints:
    """Test user-related endpoints"""
    
    @patch('src.x_api.app.XAPIClient')
    def test_get_user_by_id_success(self, mock_client_class, client, mock_settings, auth_headers):
        """Test successful user retrieval by ID"""
        # Setup mock
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.get_user.return_value = {
            'id': '12345',
            'username': 'testuser',
            'name': 'Test User',
            'description': 'A test user',
            'followers_count': 100,
            'following_count': 50,
            'tweet_count': 25,
            'verified': False,
            'profile_image_url': 'https://example.com/image.jpg',
            'created_at': '2020-01-01T00:00:00Z'
        }
        
        response = client.get("/users/12345", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "12345"
        assert data["username"] == "testuser"
        assert data["name"] == "Test User"
        
        mock_client.get_user.assert_called_once_with(user_id="12345")
    
    @patch('src.x_api.app.XAPIClient')
    def test_get_user_lookup_success(self, mock_client_class, client, mock_settings, sample_credentials):
        """Test successful user lookup"""
        # Setup mock
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.get_user.return_value = {
            'id': '12345',
            'username': 'testuser',
            'name': 'Test User',
            'description': 'A test user',
            'followers_count': 100,
            'following_count': 50,
            'tweet_count': 25,
            'verified': False,
            'profile_image_url': None,
            'created_at': None
        }
        
        headers = {"Authorization": "Bearer test_secret"}
        payload = {
            "username": "testuser",
            "credentials": sample_credentials.dict()
        }
        
        response = client.post("/users/lookup", json=payload, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        
        mock_client.get_user.assert_called_once_with(user_id=None, username="testuser")
    
    def test_get_user_lookup_missing_params(self, client, mock_settings, sample_credentials):
        """Test user lookup with missing parameters"""
        headers = {"Authorization": "Bearer test_secret"}
        payload = {
            "credentials": sample_credentials.dict()
        }
        
        response = client.post("/users/lookup", json=payload, headers=headers)
        
        assert response.status_code == 400
        assert "Either user_id or username must be provided" in response.json()["detail"]


class TestSearchEndpoints:
    """Test search-related endpoints"""
    
    @patch('src.x_api.app.XAPIClient')
    def test_search_tweets_success(self, mock_client_class, client, mock_settings, auth_headers):
        """Test successful tweet search"""
        # Setup mock
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        mock_client.search_tweets.return_value = {
            'tweets': [
                {
                    'tweet_id': '12345',
                    'text': 'Search result tweet',
                    'created_at': '2023-01-01T00:00:00Z',
                    'author_id': '67890',
                    'public_metrics': {'like_count': 10, 'retweet_count': 5},
                    'edit_history_tweet_ids': ['12345']
                }
            ],
            'result_count': 1,
            'next_token': 'token123'
        }
        
        params = {"query": "python", "max_results": 10}
        response = client.get("/search/tweets", params=params, headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["result_count"] == 1
        assert len(data["tweets"]) == 1
        assert data["tweets"][0]["text"] == "Search result tweet"
        assert data["next_token"] == "token123"
        
        mock_client.search_tweets.assert_called_once_with(
            query="python", max_results=10, sort_order="relevancy"
        )