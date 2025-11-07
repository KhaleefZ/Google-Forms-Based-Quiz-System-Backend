#!/usr/bin/env python3
"""
Database Initialization Script for Quiz Master
Creates database, collections, and indexes for the quiz system.
"""

import asyncio
import logging
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def init_database():
    """Initialize the quiz_master database with proper schema and indexes"""
    
    try:
        # Connect to MongoDB
        logger.info(f"Connecting to MongoDB...")
        client = AsyncIOMotorClient(settings.mongodb_uri)
        
        # Select the quiz_master database
        db = client[settings.database_name]
        logger.info(f"Using database: {settings.database_name}")
        
        # Create collections with validation schema
        await create_quizzes_collection(db)
        await create_users_collection(db)
        await create_responses_collection(db)
        await create_analytics_collection(db)
        
        # Create indexes for performance
        await create_indexes(db)
        
        # Insert sample data
        await insert_sample_data(db)
        
        logger.info("✅ Database initialization completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise
    finally:
        client.close()

async def create_quizzes_collection(db):
    """Create quizzes collection with validation schema"""
    logger.info("Creating quizzes collection...")
    
    # Define validation schema for quizzes
    quiz_schema = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["title", "questions", "status", "created_at"],
            "properties": {
                "title": {
                    "bsonType": "string",
                    "description": "Quiz title is required and must be a string"
                },
                "description": {
                    "bsonType": "string",
                    "description": "Quiz description"
                },
                "questions": {
                    "bsonType": "array",
                    "minItems": 1,
                    "items": {
                        "bsonType": "object",
                        "required": ["question", "options", "correct_answer"],
                        "properties": {
                            "question": {"bsonType": "string"},
                            "options": {
                                "bsonType": "array",
                                "minItems": 2,
                                "items": {"bsonType": "string"}
                            },
                            "correct_answer": {"bsonType": "string"},
                            "explanation": {"bsonType": "string"}
                        }
                    }
                },
                "status": {
                    "bsonType": "string",
                    "enum": ["draft", "approved", "archived"],
                    "description": "Quiz status must be draft, approved, or archived"
                },
                "form_id": {
                    "bsonType": "string",
                    "description": "Google Forms ID"
                },
                "form_url": {
                    "bsonType": "string",
                    "description": "Google Forms URL"
                },
                "created_at": {
                    "bsonType": "date",
                    "description": "Creation timestamp"
                },
                "approved_at": {
                    "bsonType": "date",
                    "description": "Approval timestamp"
                },
                "created_by": {
                    "bsonType": "string",
                    "description": "User ID who created the quiz"
                }
            }
        }
    }
    
    try:
        await db.create_collection("quizzes", validator=quiz_schema)
        logger.info("✅ Quizzes collection created with validation schema")
    except Exception as e:
        if "already exists" in str(e):
            logger.info("ℹ️  Quizzes collection already exists")
        else:
            raise

async def create_users_collection(db):
    """Create users collection with validation schema"""
    logger.info("Creating users collection...")
    
    user_schema = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["email", "role", "created_at"],
            "properties": {
                "email": {
                    "bsonType": "string",
                    "pattern": "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$",
                    "description": "Valid email address is required"
                },
                "name": {
                    "bsonType": "string",
                    "description": "User's full name"
                },
                "role": {
                    "bsonType": "string",
                    "enum": ["teacher", "student", "admin"],
                    "description": "User role must be teacher, student, or admin"
                },
                "google_id": {
                    "bsonType": "string",
                    "description": "Google OAuth ID"
                },
                "created_at": {
                    "bsonType": "date",
                    "description": "Account creation timestamp"
                },
                "last_login": {
                    "bsonType": "date",
                    "description": "Last login timestamp"
                },
                "is_active": {
                    "bsonType": "bool",
                    "description": "Account status"
                }
            }
        }
    }
    
    try:
        await db.create_collection("users", validator=user_schema)
        logger.info("✅ Users collection created with validation schema")
    except Exception as e:
        if "already exists" in str(e):
            logger.info("ℹ️  Users collection already exists")
        else:
            raise

async def create_responses_collection(db):
    """Create quiz responses collection"""
    logger.info("Creating responses collection...")
    
    response_schema = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["quiz_id", "form_response_id", "submitted_at"],
            "properties": {
                "quiz_id": {
                    "bsonType": "string",
                    "description": "Reference to quiz ID"
                },
                "form_response_id": {
                    "bsonType": "string",
                    "description": "Google Forms response ID"
                },
                "user_email": {
                    "bsonType": "string",
                    "description": "Email of the respondent"
                },
                "answers": {
                    "bsonType": "array",
                    "description": "Array of answers"
                },
                "score": {
                    "bsonType": "number",
                    "minimum": 0,
                    "description": "Quiz score"
                },
                "submitted_at": {
                    "bsonType": "date",
                    "description": "Submission timestamp"
                }
            }
        }
    }
    
    try:
        await db.create_collection("responses", validator=response_schema)
        logger.info("✅ Responses collection created with validation schema")
    except Exception as e:
        if "already exists" in str(e):
            logger.info("ℹ️  Responses collection already exists")
        else:
            raise

async def create_analytics_collection(db):
    """Create analytics collection for quiz statistics"""
    logger.info("Creating analytics collection...")
    
    try:
        await db.create_collection("analytics")
        logger.info("✅ Analytics collection created")
    except Exception as e:
        if "already exists" in str(e):
            logger.info("ℹ️  Analytics collection already exists")
        else:
            raise

async def create_indexes(db):
    """Create indexes for better query performance"""
    logger.info("Creating database indexes...")
    
    # Quizzes indexes
    await db.quizzes.create_index("title")
    await db.quizzes.create_index("status")
    await db.quizzes.create_index("created_at")
    await db.quizzes.create_index("created_by")
    await db.quizzes.create_index("form_id", unique=True, sparse=True)
    
    # Users indexes
    await db.users.create_index("email", unique=True)
    await db.users.create_index("google_id", unique=True, sparse=True)
    await db.users.create_index("role")
    
    # Responses indexes
    await db.responses.create_index("quiz_id")
    await db.responses.create_index("user_email")
    await db.responses.create_index("submitted_at")
    await db.responses.create_index("form_response_id", unique=True)
    
    # Compound indexes
    await db.responses.create_index([("quiz_id", 1), ("user_email", 1)])
    await db.quizzes.create_index([("status", 1), ("created_at", -1)])
    
    logger.info("✅ Database indexes created successfully")

async def insert_sample_data(db):
    """Insert sample data for testing"""
    logger.info("Inserting sample data...")
    
    # Sample teacher user
    sample_teacher = {
        "email": "teacher@example.com",
        "name": "John Doe",
        "role": "teacher",
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    # Sample student user
    sample_student = {
        "email": "student@example.com",
        "name": "Jane Smith",
        "role": "student",
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    # Sample quiz
    sample_quiz = {
        "title": "Sample Python Quiz",
        "description": "A basic quiz about Python programming",
        "questions": [
            {
                "question": "What is the correct way to create a list in Python?",
                "options": ["list = []", "list = ()", "list = {}", "list = \"\""],
                "correct_answer": "list = []",
                "explanation": "Square brackets [] are used to create lists in Python"
            },
            {
                "question": "Which of the following is a Python web framework?",
                "options": ["Django", "React", "Angular", "Vue"],
                "correct_answer": "Django",
                "explanation": "Django is a popular Python web framework"
            }
        ],
        "status": "draft",
        "created_at": datetime.utcnow(),
        "created_by": "teacher@example.com"
    }
    
    try:
        # Insert users (if they don't exist)
        await db.users.update_one(
            {"email": sample_teacher["email"]},
            {"$setOnInsert": sample_teacher},
            upsert=True
        )
        
        await db.users.update_one(
            {"email": sample_student["email"]},
            {"$setOnInsert": sample_student},
            upsert=True
        )
        
        # Insert sample quiz (if it doesn't exist)
        await db.quizzes.update_one(
            {"title": sample_quiz["title"]},
            {"$setOnInsert": sample_quiz},
            upsert=True
        )
        
        logger.info("✅ Sample data inserted successfully")
        
        # Print database statistics
        await print_database_stats(db)
        
    except Exception as e:
        logger.error(f"❌ Failed to insert sample data: {e}")
        raise

async def print_database_stats(db):
    """Print database statistics"""
    logger.info("\n📊 Database Statistics:")
    
    collections = ["quizzes", "users", "responses", "analytics"]
    
    for collection_name in collections:
        count = await db[collection_name].count_documents({})
        logger.info(f"  {collection_name}: {count} documents")
    
    # List all databases
    client = db.client
    db_list = await client.list_database_names()
    logger.info(f"\n📁 Available databases: {db_list}")

if __name__ == "__main__":
    print("🚀 Initializing Quiz Master Database...")
    print(f"📊 Database: {settings.database_name}")
    print(f"🔗 MongoDB URI: {settings.mongodb_uri}")
    print("=" * 50)
    
    asyncio.run(init_database())