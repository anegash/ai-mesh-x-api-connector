from fastapi import HTTPException, Security, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Annotated
from .config import settings

security = HTTPBearer()


async def verify_mesh_token(
    credentials: HTTPAuthorizationCredentials = Security(security),
) -> str:
    """Verify the AI Mesh bearer token for authentication"""
    if credentials.credentials != settings.mesh_bearer_secret:
        raise HTTPException(
            status_code=403, 
            detail="Invalid authentication token"
        )
    return credentials.credentials


class XCredentials:
    """X API credentials extracted from request headers"""
    def __init__(
        self,
        x_api_key: Annotated[str, Header(alias="X-API-Key")],
        x_api_secret: Annotated[str, Header(alias="X-API-Secret")],
        x_access_token: Annotated[str, Header(alias="X-Access-Token")],
        x_access_token_secret: Annotated[str, Header(alias="X-Access-Token-Secret")],
    ):
        self.api_key = x_api_key
        self.api_secret = x_api_secret
        self.access_token = x_access_token
        self.access_token_secret = x_access_token_secret


async def get_x_credentials(
    x_api_key: Annotated[str, Header(alias="X-API-Key")],
    x_api_secret: Annotated[str, Header(alias="X-API-Secret")],
    x_access_token: Annotated[str, Header(alias="X-Access-Token")],
    x_access_token_secret: Annotated[str, Header(alias="X-Access-Token-Secret")],
) -> XCredentials:
    """Extract X API credentials from request headers"""
    return XCredentials(x_api_key, x_api_secret, x_access_token, x_access_token_secret)