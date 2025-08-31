"""Authentication middleware and utilities."""

from typing import Optional
from fastapi import HTTPException, Header, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from config_simple import settings

security = HTTPBearer(auto_error=False)


async def verify_admin_pass(x_admin_pass: Optional[str] = Header(None)) -> bool:
    """
    Verify admin password from header.
    
    Args:
        x_admin_pass: Admin password from x-admin-pass header
        
    Returns:
        True if authenticated
        
    Raises:
        HTTPException: If authentication fails
    """
    if not x_admin_pass:
        raise HTTPException(
            status_code=401,
            detail="Admin authentication required. Provide x-admin-pass header."
        )
    
    if x_admin_pass != settings.admin_pass:
        raise HTTPException(
            status_code=401,
            detail="Invalid admin password"
        )
    
    return True


async def get_current_admin(authenticated: bool = Depends(verify_admin_pass)) -> bool:
    """
    Dependency to get current authenticated admin.
    
    Args:
        authenticated: Result from verify_admin_pass
        
    Returns:
        True if authenticated
    """
    return authenticated


# Optional: JWT token-based authentication for future use
def create_access_token(data: dict) -> str:
    """
    Create JWT access token (placeholder for future implementation).
    
    Args:
        data: Token payload data
        
    Returns:
        JWT token string
    """
    # TODO: Implement JWT token creation if needed
    return "placeholder_token"


def verify_token(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> dict:
    """
    Verify JWT token (placeholder for future implementation).
    
    Args:
        credentials: Bearer token credentials
        
    Returns:
        Token payload
        
    Raises:
        HTTPException: If token is invalid
    """
    # TODO: Implement JWT token verification if needed
    if not credentials:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )
    
    return {"sub": "admin"}
