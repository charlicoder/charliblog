from sqlalchemy.orm import Session
from app import models, schemas
from typing import Optional

def get_blogs(db: Session, user_id: Optional[int] = None, skip: int = 0, limit: int = 100):
    query = db.query(models.Blog)
    if user_id:
        query = query.filter(models.Blog.author_id == user_id)
    return query.offset(skip).limit(limit).all()

def get_blog(db: Session, blog_id: int):
    return db.query(models.Blog).filter(models.Blog.id == blog_id).first()

def create_blog(db: Session, blog: schemas.BlogCreate, author_id: int):
    db_blog = models.Blog(**blog.model_dump(), author_id=author_id)
    db.add(db_blog)
    db.commit()
    db.refresh(db_blog)
    return db_blog

def update_blog(db: Session, blog_id: int, blog_update: schemas.BlogUpdate):
    db_blog = get_blog(db, blog_id)
    if not db_blog:
        return None
    
    update_data = blog_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_blog, key, value)
    
    db.commit()
    db.refresh(db_blog)
    return db_blog

def delete_blog(db: Session, blog_id: int):
    db_blog = get_blog(db, blog_id)
    if not db_blog:
        return None
    db.delete(db_blog)
    db.commit()
    return db_blog
