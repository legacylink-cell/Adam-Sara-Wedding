from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timedelta, timezone
import jwt

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'lovewins')
JWT_SECRET = os.environ.get('JWT_SECRET', 'dev-secret')
JWT_ALGO = 'HS256'

app = FastAPI()
api_router = APIRouter(prefix="/api")
security = HTTPBearer(auto_error=True)


# ----------------------- Models -----------------------
class RSVPCreate(BaseModel):
    full_name: str
    email: EmailStr
    attending: str = "yes"  # "yes" | "no"
    guests: str = "0"
    meal: Optional[str] = ""
    notes: Optional[str] = ""


class RSVP(RSVPCreate):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class GuestbookCreate(BaseModel):
    name: str
    message: str


class GuestbookEntry(GuestbookCreate):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    token: str


# ----------------------- Helpers -----------------------
def serialize(doc: dict) -> dict:
    doc = {k: v for k, v in doc.items() if k != "_id"}
    if isinstance(doc.get("created_at"), datetime):
        doc["created_at"] = doc["created_at"].isoformat()
    return doc


def create_token(username: str) -> str:
    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=12),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)


def verify_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
        return payload.get("sub")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


# ----------------------- Routes -----------------------
@api_router.get("/")
async def root():
    return {"message": "Adam & Sara wedding API"}


@api_router.post("/rsvp", response_model=RSVP)
async def create_rsvp(payload: RSVPCreate):
    rsvp = RSVP(**payload.dict())
    doc = rsvp.dict()
    await db.rsvps.insert_one(doc)
    return rsvp


@api_router.get("/rsvp")
async def list_rsvps(admin: str = Depends(verify_admin)):
    docs = await db.rsvps.find().sort("created_at", -1).to_list(1000)
    return [serialize(d) for d in docs]


@api_router.post("/guestbook", response_model=GuestbookEntry)
async def create_guestbook(payload: GuestbookCreate):
    entry = GuestbookEntry(**payload.dict())
    await db.guestbook.insert_one(entry.dict())
    return entry


@api_router.get("/guestbook")
async def list_guestbook():
    docs = await db.guestbook.find().sort("created_at", -1).to_list(500)
    return [serialize(d) for d in docs]


@api_router.post("/admin/login", response_model=TokenResponse)
async def admin_login(payload: LoginRequest):
    if payload.username == ADMIN_USERNAME and payload.password == ADMIN_PASSWORD:
        return TokenResponse(token=create_token(payload.username))
    raise HTTPException(status_code=401, detail="Invalid credentials")


app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
