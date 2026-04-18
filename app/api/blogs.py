from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app import crud, schemas, auth
from app.database import get_db

router = APIRouter(prefix="/blogs", tags=["blogs"])

@router.get("/", response_model=List[schemas.BlogOut])
async def read_blogs(
    user_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all blogs. Anyone can access."""
    blogs = crud.get_blogs(db, user_id=user_id, skip=skip, limit=limit)
    return blogs

@router.post("/", response_model=schemas.BlogOut)
async def create_blog(
    blog: schemas.BlogCreate,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(auth.get_current_user)
):
    """Create a new blog. Authenticated users only."""
    return crud.create_blog(db=db, blog=blog, author_id=current_user_id)

@router.get("/{blog_id}", response_model=schemas.BlogOut)
async def read_blog(blog_id: int, request: Request, db: Session = Depends(get_db)):
    """Get a specific blog. Includes author details from auth service."""
    db_blog = crud.get_blog(db, blog_id=blog_id)
    if db_blog is None:
        raise HTTPException(status_code=404, detail="Blog not found")
    
    # Try to fetch author details if token is present
    auth_header = request.headers.get("Authorization")
    author_info = None
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        author_info = await auth.get_user_info(token)
    
    # Alternatively, if we don't have a token, we could try to call /me/ with some service-to-service auth,
    # but here we rely on the user's token or just show ID.
    # If the user is unauthenticated, they can still view the blog, just maybe without rich author details
    # or we can decide to fetch author info using a separate system token.
    # For now, let's try to get it if the token is there.
    
    blog_out = schemas.BlogOut.model_validate(db_blog)
    if author_info and author_info.get("id") == db_blog.author_id:
        blog_out.author = author_info
        
    return blog_out

@router.put("/{blog_id}", response_model=schemas.BlogOut)
async def update_blog(
    blog_id: int,
    blog_update: schemas.BlogUpdate,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(auth.get_current_user)
):
    """Update a blog. Authenticated owner only."""
    db_blog = crud.get_blog(db, blog_id=blog_id)
    if not db_blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if db_blog.author_id != current_user_id:
        raise HTTPException(
            status_code=403,
            detail="You don't have permission to update this blog"
        )
    return crud.update_blog(db=db, blog_id=blog_id, blog_update=blog_update)

@router.delete("/{blog_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_blog(
    blog_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(auth.get_current_user)
):
    """Delete a blog. Authenticated owner only."""
    db_blog = crud.get_blog(db, blog_id=blog_id)
    if not db_blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if db_blog.author_id != current_user_id:
        raise HTTPException(
            status_code=403,
            detail="You don't have permission to delete this blog"
        )
    crud.delete_blog(db=db, blog_id=blog_id)
    return None

# Auth proxy endpoints
@router.post("/auth/refresh")
async def refresh_token(refresh_data: dict):
    """Refresh JWT token via drf-auth service."""
    if "refresh" not in refresh_data:
        raise HTTPException(status_code=400, detail="Refresh token required")
    
    status_code, response_data = await auth.refresh_token(refresh_data["refresh"])
    if status_code != 200:
        raise HTTPException(status_code=status_code, detail=response_data)
    return response_data
