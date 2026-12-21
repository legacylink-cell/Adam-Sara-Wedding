from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import shutil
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

UPLOAD_DIR = ROOT_DIR / 'uploads'
UPLOAD_DIR.mkdir(exist_ok=True)
ALLOWED_EXT = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.heic'}

app = FastAPI()
api_router = APIRouter(prefix="/api")
security = HTTPBearer(auto_error=True)


# ----------------------- Models -----------------------
class RSVPCreate(BaseModel):
    full_name: str
    email: EmailStr
    attending: str = "yes"
    guests: str = "0"
    meal: Optional[str] = ""
    notes: Optional[str] = ""
    song_request: Optional[str] = ""
    song_artist: Optional[str] = ""


class RSVP(RSVPCreate):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class GuestbookCreate(BaseModel):
    name: str
    message: str


class GuestbookEntry(GuestbookCreate):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class GuestCreate(BaseModel):
    name: str
    plus_one: bool = False
    plus_one_name: Optional[str] = ""
    note: Optional[str] = ""


class Guest(GuestCreate):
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
    payload = {"sub": username, "exp": datetime.now(timezone.utc) + timedelta(hours=12)}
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


# ----------------------- Basic -----------------------
@api_router.get("/")
async def root():
    return {"message": "Adam & Sara wedding API"}


# ----------------------- RSVP -----------------------
@api_router.post("/rsvp", response_model=RSVP)
async def create_rsvp(payload: RSVPCreate):
    rsvp = RSVP(**payload.dict())
    await db.rsvps.insert_one(rsvp.dict())
    return rsvp


@api_router.get("/rsvp")
async def list_rsvps(admin: str = Depends(verify_admin)):
    docs = await db.rsvps.find().sort("created_at", -1).to_list(2000)
    return [serialize(d) for d in docs]


# ----------------------- Guestbook -----------------------
@api_router.post("/guestbook", response_model=GuestbookEntry)
async def create_guestbook(payload: GuestbookCreate):
    entry = GuestbookEntry(**payload.dict())
    await db.guestbook.insert_one(entry.dict())
    return entry


@api_router.get("/guestbook")
async def list_guestbook():
    docs = await db.guestbook.find().sort("created_at", -1).to_list(500)
    return [serialize(d) for d in docs]


# ----------------------- Guest list (invited guests) -----------------------
@api_router.get("/guests/lookup")
async def lookup_guest(name: str):
    q = (name or "").strip()
    if len(q) < 2:
        return {"matches": []}
    docs = await db.guests.find({"name": {"$regex": q, "$options": "i"}}).to_list(20)
    matches = [
        {
            "name": d["name"],
            "plus_one": d.get("plus_one", False),
            "plus_one_name": d.get("plus_one_name", ""),
            "note": d.get("note", ""),
        }
        for d in docs
    ]
    return {"matches": matches}


@api_router.get("/admin/guests")
async def admin_list_guests(admin: str = Depends(verify_admin)):
    docs = await db.guests.find().sort("created_at", -1).to_list(2000)
    return [serialize(d) for d in docs]


@api_router.post("/admin/guests", response_model=Guest)
async def admin_add_guest(payload: GuestCreate, admin: str = Depends(verify_admin)):
    guest = Guest(**payload.dict())
    await db.guests.insert_one(guest.dict())
    return guest


@api_router.delete("/admin/guests/{guest_id}")
async def admin_delete_guest(guest_id: str, admin: str = Depends(verify_admin)):
    await db.guests.delete_one({"id": guest_id})
    return {"ok": True}


# ----------------------- Photos (upload + admin approval) -----------------------
@api_router.post("/photos")
async def upload_photo(uploader_name: str = Form(...), caption: str = Form(""), file: UploadFile = File(...)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    photo_id = str(uuid.uuid4())
    stored_name = f"{photo_id}{ext}"
    dest = UPLOAD_DIR / stored_name
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)
    doc = {
        "id": photo_id,
        "filename": stored_name,
        "uploader_name": (uploader_name or "Guest").strip() or "Guest",
        "caption": (caption or "").strip()[:280],
        "approved": False,
        "created_at": datetime.now(timezone.utc),
    }
    await db.photos.insert_one(doc)
    return {"id": photo_id, "approved": False, "message": "Uploaded! Awaiting approval."}


@api_router.get("/photos")
async def list_approved_photos():
    docs = await db.photos.find({"approved": True}).sort("created_at", -1).to_list(500)
    return [
        {"id": d["id"], "uploader_name": d.get("uploader_name", "Guest"), "caption": d.get("caption", ""), "url": f"/api/photos/file/{d['filename']}"}
        for d in docs
    ]


@api_router.get("/photos/file/{filename}")
async def get_photo_file(filename: str):
    path = UPLOAD_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(str(path))


@api_router.get("/admin/photos")
async def admin_list_photos(admin: str = Depends(verify_admin)):
    docs = await db.photos.find().sort("created_at", -1).to_list(1000)
    return [
        {
            "id": d["id"],
            "uploader_name": d.get("uploader_name", "Guest"),
            "caption": d.get("caption", ""),
            "approved": d.get("approved", False),
            "url": f"/api/photos/file/{d['filename']}",
            "created_at": d["created_at"].isoformat() if isinstance(d.get("created_at"), datetime) else None,
        }
        for d in docs
    ]


@api_router.put("/admin/photos/{photo_id}/approve")
async def admin_approve_photo(photo_id: str, admin: str = Depends(verify_admin)):
    res = await db.photos.update_one({"id": photo_id}, {"$set": {"approved": True}})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"ok": True}


@api_router.delete("/admin/photos/{photo_id}")
async def admin_delete_photo(photo_id: str, admin: str = Depends(verify_admin)):
    doc = await db.photos.find_one({"id": photo_id})
    if doc:
        try:
            (UPLOAD_DIR / doc["filename"]).unlink(missing_ok=True)
        except Exception:
            pass
        await db.photos.delete_one({"id": photo_id})
    return {"ok": True}


# ----------------------- Admin auth -----------------------
@api_router.post("/admin/login", response_model=TokenResponse)
async def admin_login(payload: LoginRequest):
    if payload.username == ADMIN_USERNAME and payload.password == ADMIN_PASSWORD:
        return TokenResponse(token=create_token(payload.username))
    raise HTTPException(status_code=401, detail="Invalid credentials")


app.include_router(api_router)


@app.middleware("http")
async def add_noindex_header(request, call_next):
    response = await call_next(request)
    response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
