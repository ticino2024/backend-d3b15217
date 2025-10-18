"""Comment management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.db.session import get_db
from app.db.models.user import User
from app.db.models.recipe import Recipe
from app.db.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentUpdate, CommentResponse
from app.api.deps import get_current_user


router = APIRouter()


@router.post(
    "/",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a comment",
    description="Create a new comment on a recipe"
)
async def create_comment(
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> CommentResponse:
    """Create a new comment."""
    # Check if recipe exists
    result = await db.execute(select(Recipe).where(Recipe.id == comment_data.recipe_id))
    recipe = result.scalar_one_or_none()
    
    if not recipe or not recipe.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found"
        )
    
    # Create comment
    new_comment = Comment(
        recipe_id=comment_data.recipe_id,
        user_id=current_user.id,
        content=comment_data.content
    )
    
    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)
    
    return CommentResponse.model_validate(new_comment)


@router.put(
    "/{comment_id}",
    response_model=CommentResponse,
    summary="Update comment",
    description="Update an existing comment"
)
async def update_comment(
    comment_id: str,
    comment_data: CommentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> CommentResponse:
    """Update comment."""
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    
    if not comment or not comment.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    
    # Check if user owns this comment
    if comment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own comments"
        )
    
    # Update comment
    comment.content = comment_data.content
    
    await db.commit()
    await db.refresh(comment)
    
    return CommentResponse.model_validate(comment)


@router.delete(
    "/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete comment",
    description="Soft delete a comment"
)
async def delete_comment(
    comment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Soft delete a comment."""
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    
    if not comment or not comment.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    
    # Check if user owns this comment
    if comment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own comments"
        )
    
    comment.is_active = False
    await db.commit()


@router.get(
    "/recipe/{recipe_id}",
    response_model=List[CommentResponse],
    summary="Get recipe comments",
    description="Get all comments for a specific recipe"
)
async def get_recipe_comments(
    recipe_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> List[CommentResponse]:
    """Get recipe comments."""
    result = await db.execute(
        select(Comment)
        .where(Comment.recipe_id == recipe_id, Comment.is_active == True)
        .order_by(Comment.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    comments = result.scalars().all()
    
    return [CommentResponse.model_validate(comment) for comment in comments]


@router.get(
    "/user/me",
    response_model=List[CommentResponse],
    summary="Get my comments",
    description="Get all comments created by the current user"
)
async def get_my_comments(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[CommentResponse]:
    """Get my comments."""
    result = await db.execute(
        select(Comment)
        .where(Comment.user_id == current_user.id, Comment.is_active == True)
        .order_by(Comment.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    comments = result.scalars().all()
    
    return [CommentResponse.model_validate(comment) for comment in comments]
