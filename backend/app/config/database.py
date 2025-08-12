from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
from dotenv import load_dotenv

load_dotenv('./app/.env')


# Use the same env var name you set in your system
# Updated connection string for MongoDB - Using local MongoDB for development
MONGO_URI = os.getenv("MONGO_URI", "x")
print(f"Using MongoDB URI: {MONGO_URI}")

# Name of your DB in MongoDB
MONGO_DB_NAME = "OboAI"

# Create client connection
client = AsyncIOMotorClient(MONGO_URI)
db = client[MONGO_DB_NAME]

print(f"Connected to MongoDB at {MONGO_URI} with database {MONGO_DB_NAME}")
# health check for db connection
async def health_check():
    try:
        await db.command("ping")
        print("MongoDB is healthy")
    except Exception as e:
        print(f"MongoDB health check failed: {e}")

# Helper to convert Mongo ObjectId to str
def object_id_str(obj_id):
    return str(obj_id) if isinstance(obj_id, ObjectId) else obj_id
