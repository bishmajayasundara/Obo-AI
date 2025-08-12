from fastapi import APIRouter, HTTPException, Depends, status
from app.models.user import User
from app.crud import user_crud
from app.utils.auth import get_current_user
from typing import List, Optional
from bson import ObjectId, errors

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=User)
async def create_user(user: User):
    """
    Create a new user (public endpoint for registration).
    """
    print("Received user data:", user)
    existing_user = await user_crud.get_user_by_email(user.email)
    if existing_user:
        print(f"User with email {user.email} already exists.")
        raise HTTPException(status_code=400, detail="Email already exists")
    print("Creating user with data:", user)
    return await user_crud.create_user(user)

@router.get("/", response_model=List[User])
async def list_users(current_user: User = Depends(get_current_user)):
    """
    Get all users (protected, requires authentication).
    """
    return await user_crud.get_all_users()

@router.get("/{user_id}", response_model=User)
async def get_user(user_id: str, current_user: User = Depends(get_current_user)):
    """
    Get a specific user by ID (protected, requires authentication).
    """
    try:
        user = await user_crud.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    except errors.InvalidId:
        raise HTTPException(status_code=400, detail="Invalid user ID format")

@router.put("/{user_id}", response_model=User)
async def update_user(
    user_id: str, 
    user_update: dict, 
    current_user: User = Depends(get_current_user)
):
    """
    Update a user (protected, requires authentication).
    """
    try:
        # Check if user exists
        existing_user = await user_crud.get_user_by_id(user_id)
        if not existing_user:
            raise HTTPException(status_code=404, detail="User not found")
            
        # Update user
        updated_user = await user_crud.update_user(user_id, user_update)
        return updated_user
    except errors.InvalidId:
        raise HTTPException(status_code=400, detail="Invalid user ID format")

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str, current_user: User = Depends(get_current_user)):
    """
    Delete a user (protected, requires authentication).
    """
    try:
        # Check if user exists
        existing_user = await user_crud.get_user_by_id(user_id)
        if not existing_user:
            raise HTTPException(status_code=404, detail="User not found")
            
        # Delete user
        await user_crud.delete_user(user_id)
        return None
    except errors.InvalidId:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
