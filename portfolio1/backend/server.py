from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr, validator
from typing import List, Optional
import uuid
from datetime import datetime
from enum import Enum


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Uma Pankajam Portfolio API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Enums
class ContactStatus(str, Enum):
    new = "new"
    read = "read"
    replied = "replied"


# Contact Models
class ContactSubmissionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Full name of the person")
    email: EmailStr = Field(..., description="Valid email address")
    subject: str = Field(..., min_length=1, max_length=200, description="Message subject")
    message: str = Field(..., min_length=1, max_length=1000, description="Message content")
    
    @validator('name', 'subject', 'message')
    def validate_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Field cannot be empty')
        return v.strip()


class ContactSubmission(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    subject: str
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    status: ContactStatus = Field(default=ContactStatus.new)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class ContactSubmissionResponse(BaseModel):
    success: bool
    message: str
    submission_id: str


class ContactSubmissionsListResponse(BaseModel):
    success: bool
    data: List[ContactSubmission]


# Legacy Models (keeping for backwards compatibility)
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str


# Contact API Routes
@api_router.post("/contact", response_model=ContactSubmissionResponse)
async def submit_contact_form(
    contact_data: ContactSubmissionCreate,
    request = None
):
    try:
        # Create contact submission object
        submission = ContactSubmission(**contact_data.dict())
        
        # Optional: Add IP address and user agent for analytics/spam protection
        # if request:
        #     submission.ip_address = request.client.host
        #     submission.user_agent = request.headers.get("user-agent")
        
        # Save to database
        submission_dict = submission.dict()
        submission_dict['_id'] = submission_dict.pop('id')  # MongoDB uses _id
        
        result = await db.contact_submissions.insert_one(submission_dict)
        
        if result.inserted_id:
            return ContactSubmissionResponse(
                success=True,
                message="Thank you for your message! I will get back to you soon.",
                submission_id=submission.id
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to save contact submission")
            
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logging.error(f"Error saving contact submission: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@api_router.get("/contact/submissions", response_model=ContactSubmissionsListResponse)
async def get_contact_submissions():
    try:
        # Retrieve all contact submissions, sorted by newest first
        submissions_cursor = db.contact_submissions.find().sort("timestamp", -1)
        submissions_list = await submissions_cursor.to_list(1000)
        
        # Convert MongoDB documents to Pydantic models
        submissions = []
        for submission in submissions_list:
            # Convert MongoDB _id back to id
            submission['id'] = submission.pop('_id')
            submissions.append(ContactSubmission(**submission))
        
        return ContactSubmissionsListResponse(
            success=True,
            data=submissions
        )
        
    except Exception as e:
        logging.error(f"Error retrieving contact submissions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@api_router.get("/contact/submissions/{submission_id}")
async def get_contact_submission(submission_id: str):
    try:
        submission = await db.contact_submissions.find_one({"_id": submission_id})
        
        if not submission:
            raise HTTPException(status_code=404, detail="Contact submission not found")
        
        # Convert MongoDB _id back to id
        submission['id'] = submission.pop('_id')
        
        return {
            "success": True,
            "data": ContactSubmission(**submission)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error retrieving contact submission: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Legacy Routes (keeping for backwards compatibility)
@api_router.get("/")
async def root():
    return {"message": "Uma Pankajam Portfolio API - Contact form ready!"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
