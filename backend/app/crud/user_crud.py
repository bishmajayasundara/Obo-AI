from app.config.database import db, object_id_str, health_check
from app.models.user import User
from bson import ObjectId
from app.utils.auth import get_password_hash
from datetime import datetime

collection = db["users"]

async def create_user(user: User):
    user_dict = user.dict()
    print("Creating user with data:", user_dict)
    # Hash the password before storing
    user_dict["password"] = get_password_hash(user_dict["password"])
    # user_dict["creation"] = user.creation
    # user_dict["updated_at"] = user.updated_at
    result = await collection.insert_one(user_dict)
    return {**user_dict, "id": object_id_str(result.inserted_id)}

async def get_user_by_email(email: str):
    return await collection.find_one({"email": email})

async def get_all_users():
    users = []
    await health_check()
    print("Fetching all users:")
    async for doc in collection.find():
        doc["id"] = object_id_str(doc["_id"])
        users.append(doc)
        print(doc)
    return users

async def get_user_by_id(user_id: str):
    """Get a user by their ID."""
    # Handle both string IDs and ObjectIds
    if len(user_id) == 24:  # ObjectId is 24 characters
        try:
            user = await collection.find_one({"_id": ObjectId(user_id)})
            if user:
                user["id"] = object_id_str(user["_id"])
                return user
        except:
            pass
    
    # If ObjectId conversion failed or it's a custom ID
    return await collection.find_one({"id": user_id})

async def update_user(user_id: str, user_update: dict):
    """Update a user's information."""
    # Remove fields that shouldn't be updated
    if "id" in user_update:
        del user_update["id"]
    if "_id" in user_update:
        del user_update["_id"]
    
    # Update timestamp
    user_update["updated_at"] = datetime.now().isoformat()
    
    # Try to update by ObjectId first
    result = None
    if len(user_id) == 24:
        try:
            result = await collection.update_one(
                {"_id": ObjectId(user_id)}, {"$set": user_update}
            )
            if result.matched_count:
                updated_user = await get_user_by_id(user_id)
                return updated_user
        except:
            pass
    
    # If ObjectId update failed or it's a custom ID
    result = await collection.update_one(
        {"id": user_id}, {"$set": user_update}
    )
    
    if result.matched_count:
        return await get_user_by_id(user_id)
    return None

async def delete_user(user_id: str):
    """Delete a user."""
    # Try to delete by ObjectId first
    if len(user_id) == 24:
        try:
            result = await collection.delete_one({"_id": ObjectId(user_id)})
            if result.deleted_count:
                return True
        except:
            pass
    
    # If ObjectId deletion failed or it's a custom ID
    result = await collection.delete_one({"id": user_id})
    return result.deleted_count > 0
