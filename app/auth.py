import httpx
import os
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

load_dotenv()

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:8000")

security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{AUTH_SERVICE_URL}/api/auth/token/verify/",
                json={"token": token}
            )
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired token",
                )
            
            # Since verify doesn't return user_id, we fetch it from /me/
            user_info_response = await client.get(
                f"{AUTH_SERVICE_URL}/api/auth/me/",
                headers={"Authorization": f"Bearer {token}"}
            )
            if user_info_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Could not fetch user information",
                )
            
            user_data = user_info_response.json()
            return user_data["id"] # Return the user_id
            
        except httpx.RequestError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Authentication service unreachable",
            )

async def get_user_info(token: str):
    """Helper to fetch full user info for author details."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{AUTH_SERVICE_URL}/api/auth/me/",
                headers={"Authorization": f"Bearer {token}"}
            )
            if response.status_code == 200:
                return response.json()
            return None
        except httpx.RequestError:
            return None

async def refresh_token(refresh_token: str):
    """Proxy call to refresh token."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{AUTH_SERVICE_URL}/api/auth/token/refresh/",
                json={"refresh": refresh_token}
            )
            return response.status_code, response.json()
        except httpx.RequestError:
            return 503, {"detail": "Authentication service unreachable"}
