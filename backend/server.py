from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks, UploadFile, File, Request, Depends
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import hmac
import hashlib
import base64
import json as _json
import time as _time
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import httpx
import shutil
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
import cloudinary
import cloudinary.uploader

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure Cloudinary
cloudinary.config(
    cloud_name=os.environ.get('CLOUDINARY_CLOUD_NAME'),
    api_key=os.environ.get('CLOUDINARY_API_KEY'),
    api_secret=os.environ.get('CLOUDINARY_API_SECRET'),
    secure=True
)

# Create uploads directory (for backward compatibility)
UPLOADS_DIR = ROOT_DIR / 'uploads'
UPLOADS_DIR.mkdir(exist_ok=True)

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Beds24 Configuration
BEDS24_API_URL = "https://api.beds24.com/v2"
BEDS24_TOKEN = os.environ.get('BEDS24_TOKEN', '')
BEDS24_REFRESH_TOKEN = os.environ.get('BEDS24_REFRESH_TOKEN', '')

# Sync Configuration
BEDS24_SYNC_ENABLED = os.environ.get('BEDS24_SYNC_ENABLED', 'true').lower() == 'true'
BEDS24_SYNC_INTERVAL_HOURS = int(os.environ.get('BEDS24_SYNC_INTERVAL_HOURS', '1'))

# Admin Configuration
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'orso2024')

async def get_admin_password() -> str:
    return ADMIN_PASSWORD


# ============== ADMIN TOKEN AUTH ==============
# /admin/login returns a signed, expiring token. Every route that writes data
# (or reveals hidden/draft content) depends on require_admin(). Public reads
# stay open: the website itself needs them.
ADMIN_TOKEN_TTL_SECONDS = 12 * 3600
# Set ADMIN_TOKEN_SECRET in production. The fallback is derived from the Mongo
# URL (already a secret) so tokens survive restarts and multiple instances.
_ADMIN_TOKEN_SECRET = (
    os.environ.get('ADMIN_TOKEN_SECRET')
    or hashlib.sha256(("admin-token|" + os.environ['MONGO_URL'] + "|" + os.environ['DB_NAME']).encode()).hexdigest()
).encode()


def _password_fingerprint(password: str) -> str:
    # ties a token to the password it was issued for: changing the password revokes all tokens
    return hmac.new(_ADMIN_TOKEN_SECRET, ("pw|" + (password or "")).encode(), hashlib.sha256).hexdigest()[:24]


def create_admin_token(password: str) -> str:
    payload = {"exp": int(_time.time()) + ADMIN_TOKEN_TTL_SECONDS, "pf": _password_fingerprint(password)}
    body = base64.urlsafe_b64encode(_json.dumps(payload, separators=(",", ":")).encode()).decode().rstrip("=")
    sig = hmac.new(_ADMIN_TOKEN_SECRET, body.encode(), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


async def require_admin(request: Request):
    """FastAPI dependency: 401 unless a valid admin bearer token is presented."""
    denied = HTTPException(status_code=401, detail="Authentification administrateur requise")
    header = request.headers.get("authorization") or ""
    if not header.lower().startswith("bearer "):
        raise denied
    token = header[7:].strip()
    body, _, sig = token.partition(".")
    if not body or not sig:
        raise denied
    expected = hmac.new(_ADMIN_TOKEN_SECRET, body.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        raise denied
    try:
        payload = _json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    except Exception:
        raise denied
    if int(payload.get("exp", 0)) < int(_time.time()):
        raise HTTPException(status_code=401, detail="Session administrateur expirée, reconnectez-vous")
    if not hmac.compare_digest(str(payload.get("pf", "")), _password_fingerprint(await get_admin_password())):
        raise denied
    return True

# Brevo Configuration
BREVO_API_KEY = os.environ.get('BREVO_API_KEY', '')
BREVO_SENDER_EMAIL = os.environ.get('BREVO_SENDER_EMAIL', 'contact@gt-bnb.com')
BREVO_SENDER_NAME = os.environ.get('BREVO_SENDER_NAME', 'Cosy Casa')
CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', 'contact@cosycasa.fr')

# Booking / FLUXIA Configuration
# Percentage of the total price collected at booking time. The balance is
# debited by FLUXIA 30 days before arrival (see contrat de réservation directe,
# art. 4.3). Decided 2026-09-14: 20 % at booking, balance 30 days before arrival.
# Do NOT deploy with 20 until Beds24 collects 20 % on the booking page AND the
# J-30 balance auto-charge (pending payment on the auto action) is configured,
# otherwise the unpaid balance is on the conciergerie (note FLUXIA §4).
BOOKING_DEPOSIT_PERCENT = int(os.environ.get('BOOKING_DEPOSIT_PERCENT', '20'))
BOOKING_BALANCE_DUE_DAYS = 30
# Bump whenever the CGV / contract text shown on the site changes so that
# stored consents can be matched to the exact version accepted.
CGV_VERSION = os.environ.get('CGV_VERSION', '2026-09-13')

def effective_deposit_percent(check_in: str) -> int:
    """Contract art. 4.3: full price is due at booking when arrival is less
    than BOOKING_BALANCE_DUE_DAYS away, otherwise only the deposit."""
    try:
        arrival = datetime.strptime(check_in, "%Y-%m-%d").date()
    except ValueError:
        return 100
    days_until_arrival = (arrival - datetime.now(timezone.utc).date()).days
    if days_until_arrival < BOOKING_BALANCE_DUE_DAYS:
        return 100
    return BOOKING_DEPOSIT_PERCENT

# Beds24 Property Template 4 holds the owner's name and personal address, used
# as the issuer block of guest invoices (FLUXIA: invoices are issued in the
# owner's name). `templates` is returned by the public API, so this slot must
# never be stored nor used as a description candidate.
# Allowlist rather than blocklist: the frontends only read templates 1, 2 and 5 (description
# fallback). Everything else stays out of the public API: template4 = owner identity for
# invoices, 3/6/7/8 = contract texts, and ROOM-level template3 holds private links (Drive,
# Jotform, welcome guides) that the merge below would otherwise publish.
PUBLIC_TEMPLATE_KEYS = {"template1", "template2", "template5"}


def strip_private_templates(templates: Dict) -> Dict:
    return {k: v for k, v in (templates or {}).items() if k in PUBLIC_TEMPLATE_KEYS}


def _get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"

# Create the main app
app = FastAPI(title="Cosy Casa API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Initialize scheduler
scheduler = AsyncIOScheduler()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============== SITE SETTINGS ==============

class SiteSettings(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = "site_settings"
    images: Dict[str, str] = {}
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Default site images - organized by page
DEFAULT_SITE_IMAGES = {
    # Page d'accueil
    "home_hero": "https://images.unsplash.com/photo-1747512281554-1e259aab3cd2?w=1920&q=80",
    "home_category_vue_mer": "https://images.unsplash.com/photo-1744271688484-f0fa9dabf4b4?w=800",
    "home_category_plage_a_pieds": "https://images.unsplash.com/photo-1567525078525-cdae8c7f25c5?w=800",
    "home_category_pieds_dans_eau": "https://images.unsplash.com/photo-1662320281809-f03a655bc42f?w=800",
    "home_concept": "https://images.unsplash.com/photo-1758548157747-285c7012db5b?w=800&q=80",
    "home_cta": "https://images.unsplash.com/photo-1768424694845-edc1bab43419?w=1920&q=80",
    # Page Services
    "services_hero": "https://images.unsplash.com/photo-1766928102073-789c1ec6c2da?w=1920&q=80",
    "services_lifestyle": "https://images.unsplash.com/photo-1766928102073-789c1ec6c2da?w=800&q=80",
    "services_intendance": "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80",
    "services_experiences": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800&q=80",
    # Page Contact
    "contact_hero": "https://images.unsplash.com/photo-1768424694845-edc1bab43419?w=1920&q=80",
    "contact_page": "https://images.unsplash.com/photo-1459411552884-841db9b3cc2a?w=800&q=80",
    # Page Propriétés
    "properties_hero": "https://images.unsplash.com/photo-1747512281554-1e259aab3cd2?w=1920&q=80",
}

@api_router.get("/settings/images")
async def get_site_images():
    """Get all site images"""
    settings = await db.site_settings.find_one({"id": "site_settings"}, {"_id": 0})
    if settings and settings.get("images"):
        # Merge with defaults (in case new image keys are added)
        images = {**DEFAULT_SITE_IMAGES, **settings["images"]}
        return {"images": images}
    return {"images": DEFAULT_SITE_IMAGES}

@api_router.put("/settings/images", dependencies=[Depends(require_admin)])
async def update_site_images(images: Dict[str, str]):
    """Update site images"""
    await db.site_settings.update_one(
        {"id": "site_settings"},
        {
            "$set": {
                "images": images,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
        },
        upsert=True
    )
    return {"success": True, "message": "Images updated"}

@api_router.put("/settings/images/{image_key}", dependencies=[Depends(require_admin)])
async def update_single_image(image_key: str, url: str = None):
    """Update a single site image"""
    if not url:
        raise HTTPException(status_code=400, detail="URL is required")
    await db.site_settings.update_one(
        {"id": "site_settings"},
        {
            "$set": {
                f"images.{image_key}": url,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
        },
        upsert=True
    )
    return {"success": True, "message": f"Image {image_key} updated"}

# ============== SERVICES PDF SETTINGS ==============

@api_router.get("/settings/services-pdf")
async def get_services_pdf():
    """Get services PDF URL"""
    settings = await db.site_settings.find_one({"id": "site_settings"}, {"_id": 0})
    if settings and settings.get("services_pdf_url"):
        return {"services_pdf_url": settings["services_pdf_url"]}
    return {"services_pdf_url": None}

@api_router.put("/settings/services-pdf", dependencies=[Depends(require_admin)])
async def update_services_pdf(url: str):
    """Update services PDF URL"""
    await db.site_settings.update_one(
        {"id": "site_settings"},
        {
            "$set": {
                "services_pdf_url": url,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
        },
        upsert=True
    )
    return {"success": True, "message": "Services PDF URL updated"}

# ============== BOOKING SETTINGS (public) ==============

@api_router.get("/settings/booking")
async def get_booking_settings():
    """Public booking rules the frontend needs before redirecting to Beds24."""
    return {
        "deposit_percent": BOOKING_DEPOSIT_PERCENT,
        "balance_due_days": BOOKING_BALANCE_DUE_DAYS,
        "cgv_version": CGV_VERSION,
        "payment_collector": "GRAVITIMMO / FLUXIA",
    }

# ============== TRENDING CARDS (HOMEPAGE) ==============

DEFAULT_TRENDING_CARDS = [
    {
        "image": "",
        "title": {"fr": "Conciergerie à Lecci", "en": "Concierge in Lecci", "es": "Conserjería en Lecci", "it": "Portineria a Lecci"},
        "description": {"fr": "", "en": "", "es": "", "it": ""},
        "link": "/conciergerie-cosy-casa-a-lecci",
    },
    {
        "image": "",
        "title": {"fr": "Conciergerie à Pinarello", "en": "Concierge in Pinarello", "es": "Conserjería en Pinarello", "it": "Portineria a Pinarello"},
        "description": {"fr": "", "en": "", "es": "", "it": ""},
        "link": "/conciergerie-cosy-casa-a-pinarello",
    },
    {
        "image": "",
        "title": {"fr": "Conciergerie en Corse", "en": "Concierge in Corsica", "es": "Conserjería en Córcega", "it": "Portineria in Corsica"},
        "description": {"fr": "", "en": "", "es": "", "it": ""},
        "link": "/conciergerie-cosy-casa-a-corse",
    },
]

@api_router.get("/trending")
async def get_trending_cards():
    """Get the 3 trending cards displayed on the homepage."""
    settings = await db.site_settings.find_one({"id": "site_settings"}, {"_id": 0})
    cards = settings.get("trending_cards") if settings else None
    if not cards or len(cards) != 3:
        return {"cards": DEFAULT_TRENDING_CARDS}
    return {"cards": cards}

@api_router.put("/trending", dependencies=[Depends(require_admin)])
async def update_trending_cards(cards: List[Dict[str, Any]]):
    """Update the 3 trending cards (expects exactly 3 entries)."""
    if not isinstance(cards, list) or len(cards) != 3:
        raise HTTPException(status_code=400, detail="Exactly 3 trending cards required")
    await db.site_settings.update_one(
        {"id": "site_settings"},
        {
            "$set": {
                "trending_cards": cards,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
        },
        upsert=True,
    )
    return {"success": True, "message": "Trending cards updated"}

# ============== FILE UPLOAD (CLOUDINARY) ==============

ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.pdf'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

@api_router.post("/upload/image", dependencies=[Depends(require_admin)])
async def upload_image(file: UploadFile = File(...)):
    """Upload an image file to Cloudinary and return its URL"""
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Read file content
    content = await file.read()
    
    # Validate file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Max 10MB")
    
    try:
        # Upload to Cloudinary
        import io
        is_image = file_ext in {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
        upload_opts = {
            "folder": "cosycasa",
            "resource_type": "auto",
        }
        if is_image:
            # Transformation appliquée à l'original stocké : limite la taille max
            # et compresse intelligemment → réduit le stockage et accélère les futures
            # transformations à la livraison.
            upload_opts["transformation"] = [
                {"width": 2400, "height": 1600, "crop": "limit"},
                {"quality": "auto:good"},
                {"fetch_format": "auto"},
            ]
            # Pré-génère les variantes courantes en synchrone → 1ère vue instantanée
            # côté client (les URLs avec ces tailles sont déjà en cache CDN).
            upload_opts["eager"] = [
                {"width": 400, "crop": "limit", "quality": "auto", "fetch_format": "auto"},
                {"width": 800, "crop": "limit", "quality": "auto", "fetch_format": "auto"},
                {"width": 1200, "crop": "limit", "quality": "auto", "fetch_format": "auto"},
                {"width": 1920, "crop": "limit", "quality": "auto", "fetch_format": "auto"},
            ]
            upload_opts["eager_async"] = False
        result = cloudinary.uploader.upload(io.BytesIO(content), **upload_opts)
        
        # Get the secure URL from Cloudinary
        image_url = result.get('secure_url')
        
        logger.info(f"Image uploaded to Cloudinary: {image_url}")
        return {
            "success": True,
            "url": image_url,
            "public_id": result.get('public_id')
        }
    except Exception as e:
        logger.error(f"Cloudinary upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@api_router.get("/uploads/{filename}")
async def get_uploaded_image(filename: str):
    """Serve uploaded images (backward compatibility for local files)"""
    from fastapi.responses import FileResponse
    
    file_path = UPLOADS_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    
    # Determine content type
    ext = Path(filename).suffix.lower()
    content_types = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp',
        '.gif': 'image/gif'
    }
    content_type = content_types.get(ext, 'application/octet-stream')
    
    return FileResponse(file_path, media_type=content_type)

# ============== MODELS ==============

class PropertyCategory(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    name_en: str
    name_es: str
    name_it: str
    slug: str
    image: str
    description: Optional[str] = None

class PropertyAmenity(BaseModel):
    name: str
    icon: Optional[str] = None

class Property(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    beds24_id: Optional[str] = None
    beds24_room_id: Optional[str] = None  # Room type ID for booking
    name: str
    slug: str
    description: Dict[str, str]  # {fr, en, es, it}
    short_description: Dict[str, str]
    location: str
    city: str
    category: str  # vue_mer, plage_a_pieds, pieds_dans_eau
    images: List[str]
    max_guests: int
    bedrooms: int
    bathrooms: int
    amenities: List[str]
    feature_codes: Optional[List[str]] = []  # Beds24 feature codes
    price_from: Optional[float] = None
    currency: str = "EUR"
    is_showcase: bool = False  # True = vitrine only, no booking
    is_active: bool = True
    # FLUXIA rule: a property may only be published if FLUXIA holds its mandate.
    # Toggled from the admin; public endpoints exclude fluxia_mandate == False.
    fluxia_mandate: bool = True
    coordinates: Optional[Dict[str, float]] = None
    # Beds24 specific fields
    min_stay: Optional[int] = None
    max_stay: Optional[int] = None
    security_deposit: Optional[float] = None
    cleaning_fee: Optional[float] = None
    check_in_start: Optional[str] = None
    check_in_end: Optional[str] = None
    check_out_end: Optional[str] = None
    booking_url: Optional[str] = None  # Beds24 booking page URL
    payment_settings: Optional[Dict] = None  # Stripe/payment gateway settings
    templates: Optional[Dict[str, str]] = None  # Beds24 templates (descriptions, etc)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PropertyCreate(BaseModel):
    beds24_id: Optional[str] = None
    name: str
    slug: str
    description: Dict[str, str]
    short_description: Dict[str, str]
    location: str
    city: str
    category: str
    images: List[str]
    max_guests: int
    bedrooms: int
    bathrooms: int
    amenities: List[str]
    price_from: Optional[float] = None
    is_showcase: bool = False
    coordinates: Optional[Dict[str, float]] = None

class BookingRequest(BaseModel):
    property_id: str
    room_id: Optional[str] = None
    check_in: str
    check_out: str
    guests: int
    num_adult: int = 1
    num_child: int = 0
    guest_name: str
    guest_email: EmailStr
    guest_phone: str
    special_requests: Optional[str] = None
    total_price: float
    currency: str = "EUR"

class Booking(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    property_id: str
    beds24_booking_id: Optional[str] = None
    check_in: str
    check_out: str
    guests: int
    num_adult: int = 1
    num_child: int = 0
    guest_name: str
    guest_email: str
    guest_phone: str
    special_requests: Optional[str] = None
    total_price: float
    currency: str = "EUR"
    status: str = "pending"  # pending, confirmed, cancelled
    payment_status: str = "pending"  # pending, paid, refunded
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ContactRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    phone: Optional[str] = None
    subject: str
    message: str
    property_id: Optional[str] = None
    language: str = "fr"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ContactRequestCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    subject: str
    message: str
    property_id: Optional[str] = None
    language: str = "fr"

class AvailabilityCheck(BaseModel):
    property_id: str
    check_in: str
    check_out: str
    guests: int

class PriceQuote(BaseModel):
    available: bool
    total_price: Optional[float] = None
    currency: str = "EUR"
    nights: int
    price_per_night: Optional[float] = None
    cleaning_fee: Optional[float] = None
    security_deposit: Optional[float] = None
    service_fee: Optional[float] = None
    taxes: Optional[float] = None
    breakdown: Optional[List[Dict]] = None
    message: Optional[str] = None

class BookingConsentCreate(BaseModel):
    """Proof that the guest accepted the CGV / contract before paying.

    Recorded before the redirect to the Beds24 payment page, because the
    guest identity is only collected on Beds24's side. The record is matched
    to the Beds24 booking afterwards by property + dates + amount.
    """
    property_id: str
    check_in: str
    check_out: str
    guests: int
    children: int = 0
    total_price: float
    currency: str = "EUR"
    deposit_percent: int
    language: str = "fr"
    cgv_version: str

# ============== BEDS24 SERVICE ==============

class Beds24Service:
    def __init__(self):
        self.base_url = BEDS24_API_URL
        self.token = BEDS24_TOKEN
        self.refresh_token = BEDS24_REFRESH_TOKEN
        self._token_loaded = False
        
    async def _load_token_from_db(self):
        """Load token from database if available (persisted after refresh)"""
        if self._token_loaded:
            return
        try:
            settings = await db.site_settings.find_one({"id": "beds24_tokens"})
            if settings:
                if settings.get("token"):
                    self.token = settings["token"]
                if settings.get("refresh_token"):
                    self.refresh_token = settings["refresh_token"]
                logger.info("Loaded Beds24 tokens from database")
            self._token_loaded = True
        except Exception as e:
            logger.error(f"Error loading tokens from DB: {e}")
            self._token_loaded = True
    
    async def _save_token_to_db(self):
        """Save refreshed token to database for persistence"""
        try:
            await db.site_settings.update_one(
                {"id": "beds24_tokens"},
                {
                    "$set": {
                        "token": self.token,
                        "refresh_token": self.refresh_token,
                        "updated_at": datetime.now(timezone.utc).isoformat()
                    }
                },
                upsert=True
            )
            logger.info("Saved Beds24 tokens to database")
        except Exception as e:
            logger.error(f"Error saving tokens to DB: {e}")
        
    async def _get_headers(self):
        await self._load_token_from_db()
        return {
            "accept": "application/json",
            "token": self.token
        }
    
    async def refresh_access_token(self):
        """Refresh the access token using refresh token"""
        await self._load_token_from_db()
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/authentication/token",
                    headers={
                        "accept": "application/json",
                        "refreshToken": self.refresh_token
                    }
                )
                if response.status_code == 200:
                    data = response.json()
                    new_token = data.get("token")
                    if new_token:
                        self.token = new_token
                        # Also update refresh token if provided
                        if data.get("refreshToken"):
                            self.refresh_token = data["refreshToken"]
                        # Persist to database
                        await self._save_token_to_db()
                        logger.info("Successfully refreshed and saved Beds24 token")
                        return True
                else:
                    logger.error(f"Token refresh failed with status {response.status_code}: {response.text[:200]}")
        except Exception as e:
            logger.error(f"Failed to refresh token: {e}")
        return False
    
    async def get_properties(self, retry: bool = True) -> List[Dict]:
        """Get all properties from Beds24"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/properties",
                    headers=await self._get_headers(),
                    params={"includeAllRooms": "true"}
                )
                if response.status_code == 200:
                    return response.json().get("data", [])
                elif response.status_code == 401 and retry:
                    logger.warning("Token expired, refreshing...")
                    if await self.refresh_access_token():
                        return await self.get_properties(retry=False)
                else:
                    logger.error(f"get_properties failed: {response.status_code}")
        except Exception as e:
            logger.error(f"Error fetching Beds24 properties: {e}")
        return []
    
    async def get_property(self, property_id: str, retry: bool = True) -> Optional[Dict]:
        """Get single property details from Beds24"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/properties/{property_id}",
                    headers=await self._get_headers(),
                    params={
                        "includeAllRooms": "true",
                        "includePriceRules": "true"
                    }
                )
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 401 and retry:
                    logger.warning("Token expired, refreshing...")
                    if await self.refresh_access_token():
                        return await self.get_property(property_id, retry=False)
        except Exception as e:
            logger.error(f"Error fetching Beds24 property {property_id}: {e}")
        return None
    
    async def get_rooms_for_property(self, property_id: str) -> List[str]:
        """Get room IDs for a property from Beds24"""
        try:
            prop_data = await self.get_property(property_id)
            if prop_data and "data" in prop_data:
                rooms = prop_data["data"].get("rooms", [])
                return [str(room.get("id")) for room in rooms if room.get("id")]
            elif prop_data:
                rooms = prop_data.get("rooms", [])
                return [str(room.get("id")) for room in rooms if room.get("id")]
        except Exception as e:
            logger.error(f"Error getting rooms for property {property_id}: {e}")
        return []
    
    async def get_property_images(self, property_id: str, retry: bool = True) -> List[str]:
        """Get images for a property from Beds24"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/properties/{property_id}/images",
                    headers=await self._get_headers()
                )
                if response.status_code == 200:
                    data = response.json()
                    images = []
                    if isinstance(data, list):
                        for img in data:
                            if img.get("url"):
                                images.append(img["url"])
                    return images
                elif response.status_code == 401 and retry:
                    logger.warning("Token expired in get_property_images, refreshing...")
                    if await self.refresh_access_token():
                        return await self.get_property_images(property_id, retry=False)
        except Exception as e:
            logger.error(f"Error fetching images for property {property_id}: {e}")
        return []
    
    async def get_calendar(self, room_id: str, from_date: str, to_date: str, retry: bool = True) -> Dict:
        """Get calendar availability and pricing from Beds24"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/inventory/rooms/calendar",
                    headers=await self._get_headers(),
                    params={
                        "roomId": room_id,
                        "startDate": from_date,
                        "endDate": to_date,
                        "includeNumAvail": "true"  # Include availability data
                    }
                )
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Calendar response for room {room_id}: {str(result)[:500]}")
                    return result
                elif response.status_code == 401 and retry:
                    # Token expired, refresh and retry
                    await self.refresh_access_token()
                    return await self.get_calendar(room_id, from_date, to_date, retry=False)
                else:
                    logger.warning(f"Calendar API returned {response.status_code}: {response.text[:200]}")
        except Exception as e:
            logger.error(f"Error fetching calendar for room {room_id}: {e}")
        return {"data": []}
    
    async def get_offers(self, room_id: str, from_date: str, to_date: str, occupancy: int, retry: bool = True) -> Dict:
        """Get price offers for specific dates"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                params = {
                    "roomId": room_id,
                    "arrival": from_date,
                    "departure": to_date
                }
                if occupancy:
                    params["numAdults"] = str(occupancy)
                    
                response = await client.get(
                    f"{self.base_url}/inventory/rooms/offers",
                    headers=await self._get_headers(),
                    params=params
                )
                logger.info(f"Beds24 offers API response status: {response.status_code}")
                logger.info(f"Beds24 offers API response: {response.text[:1000] if response.text else 'empty'}")
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 401 and retry:
                    # Token expired, refresh and retry
                    await self.refresh_access_token()
                    return await self.get_offers(room_id, from_date, to_date, occupancy, retry=False)
        except Exception as e:
            logger.error(f"Error fetching offers for room {room_id}: {e}")
        return {}
    
    async def get_daily_prices(self, room_id: str, from_date: str, to_date: str, retry: bool = True) -> Dict:
        """Get daily prices for specific dates with BeyondPricing support"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/inventory/rooms/calendar",
                    headers=await self._get_headers(),
                    params={
                        "roomId": room_id,
                        "startDate": from_date,
                        "endDate": to_date,
                        "includePrices": "true",
                        "includeLinkedPrices": "true",
                        "includeChannels": "true"
                    }
                )
                logger.info(f"Beds24 daily prices response: {response.text[:500] if response.text else 'empty'}")
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 401 and retry:
                    await self.refresh_access_token()
                    return await self.get_daily_prices(room_id, from_date, to_date, retry=False)
        except Exception as e:
            logger.error(f"Error fetching daily prices for room {room_id}: {e}")
        return {}
    
    async def create_booking(self, booking_data: Dict, retry: bool = True) -> Dict:
        """Create a booking in Beds24"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                payload = [{
                    "roomId": int(booking_data.get("room_id")) if booking_data.get("room_id") else None,
                    "arrival": booking_data.get("check_in"),
                    "departure": booking_data.get("check_out"),
                    "numAdult": booking_data.get("guests", 1),
                    "guestFirstName": booking_data.get("guest_name", "").split()[0] if booking_data.get("guest_name") else "",
                    "guestName": booking_data.get("guest_name", ""),
                    "guestEmail": booking_data.get("guest_email"),
                    "guestPhone": booking_data.get("guest_phone"),
                    "price": booking_data.get("total_price"),
                    "currency": booking_data.get("currency", "EUR"),
                    "notes": booking_data.get("special_requests", ""),
                    "source": "website"
                }]
                
                logger.info(f"Beds24 booking payload: {payload}")
                
                response = await client.post(
                    f"{self.base_url}/bookings",
                    headers=await self._get_headers(),
                    json=payload
                )
                
                logger.info(f"Beds24 booking response status: {response.status_code}")
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    logger.info(f"Beds24 booking response: {result}")
                    if result and isinstance(result, list) and len(result) > 0:
                        # Extract booking ID from the response
                        booking_response = result[0]
                        if booking_response.get("success") and "new" in booking_response:
                            # Return with the booking ID
                            return {
                                "success": True,
                                "bookId": booking_response["new"].get("id"),
                                "id": booking_response["new"].get("id"),
                                "price": booking_response["new"].get("price")
                            }
                        return booking_response
                    return result if result else {"success": False, "error": "Empty response"}
                elif response.status_code == 401 and retry:
                    # Token expired, refresh and retry
                    await self.refresh_access_token()
                    return await self.create_booking(booking_data, retry=False)
                else:
                    logger.error(f"Beds24 booking error: {response.status_code} - {response.text}")
                    return {"success": False, "error": f"API error: {response.status_code}"}
        except Exception as e:
            logger.error(f"Error creating Beds24 booking: {e}")
        return {"success": False, "error": "Failed to create booking"}

beds24_service = Beds24Service()

# ============== API ROUTES ==============

@api_router.get("/")
async def root():
    return {"message": "Cosy Casa API", "version": "1.0.0"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

# --- Categories ---
@api_router.get("/categories", response_model=List[PropertyCategory])
async def get_categories():
    """Get all property categories"""
    categories = [
        PropertyCategory(
            id="vue_mer",
            name="Vue Mer",
            name_en="Sea View",
            name_es="Vista al Mar",
            name_it="Vista Mare",
            slug="vue-mer",
            image="https://images.unsplash.com/photo-1744271688484-f0fa9dabf4b4?w=800",
            description="Des propriétés avec une vue imprenable sur la mer"
        ),
        PropertyCategory(
            id="plage_a_pieds",
            name="Plage à Pieds",
            name_en="Beach Walking Distance",
            name_es="Playa a Pie",
            name_it="Spiaggia a Piedi",
            slug="plage-a-pieds",
            image="https://images.unsplash.com/photo-1567525078525-cdae8c7f25c5?w=800",
            description="Accédez à la plage en quelques minutes à pied"
        ),
        PropertyCategory(
            id="pieds_dans_eau",
            name="Pieds dans l'Eau",
            name_en="Waterfront",
            name_es="Frente al Mar",
            name_it="Direttamente sul Mare",
            slug="pieds-dans-leau",
            image="https://images.unsplash.com/photo-1662320281809-f03a655bc42f?w=800",
            description="Le luxe ultime: la plage à vos pieds"
        )
    ]
    return categories

# --- Admin Auth ---
class AdminLoginRequest(BaseModel):
    password: str

@api_router.post("/admin/login")
async def admin_login(request: AdminLoginRequest):
    """Validate admin password"""
    if hmac.compare_digest(request.password.encode(), ADMIN_PASSWORD.encode()):
        return {"success": True, "message": "Authentication successful", "token": create_admin_token(ADMIN_PASSWORD)}
    raise HTTPException(status_code=401, detail="Invalid password")


# --- Sectors (SEO Pages) ---
class SectorOffer(BaseModel):
    title_fr: str = ""
    title_en: str = ""
    title_es: str = ""
    title_it: str = ""
    desc_fr: str = ""
    desc_en: str = ""
    desc_es: str = ""
    desc_it: str = ""

class SectorAdvantage(BaseModel):
    title_fr: str = ""
    title_en: str = ""
    title_es: str = ""
    title_it: str = ""
    desc_fr: str = ""
    desc_en: str = ""
    desc_es: str = ""
    desc_it: str = ""

class SectorCreate(BaseModel):
    slug: str
    city_fr: str
    city_en: str = ""
    city_es: str = ""
    city_it: str = ""
    meta_description_fr: str = ""
    meta_description_en: str = ""
    intro_fr: str = ""
    intro_en: str = ""
    intro_es: str = ""
    intro_it: str = ""
    intro2_fr: str = ""
    intro2_en: str = ""
    intro2_es: str = ""
    intro2_it: str = ""
    offers: List[SectorOffer] = []
    advantages: List[SectorAdvantage] = []
    hero_image: str = ""
    is_active: bool = True
    order: int = 0

@api_router.get("/sectors")
async def get_sectors(request: Request, include_hidden: Optional[bool] = False):
    """Get all sectors"""
    if include_hidden:
        await require_admin(request)
    query = {} if include_hidden else {"is_active": True}
    sectors = await db.sectors.find(query, {"_id": 0}).sort("order", 1).to_list(50)
    return sectors

@api_router.get("/sectors/{slug}")
async def get_sector(slug: str):
    """Get single sector by slug"""
    sector = await db.sectors.find_one({"slug": slug}, {"_id": 0})
    if not sector:
        raise HTTPException(status_code=404, detail="Sector not found")
    return sector

@api_router.post("/sectors", dependencies=[Depends(require_admin)])
async def create_sector(sector: SectorCreate):
    """Create a new sector"""
    existing = await db.sectors.find_one({"slug": sector.slug})
    if existing:
        raise HTTPException(status_code=400, detail="A sector with this slug already exists")
    
    sector_data = sector.model_dump()
    sector_data["id"] = str(uuid.uuid4())
    sector_data["created_at"] = datetime.now(timezone.utc).isoformat()
    sector_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    # Convert offers/advantages to dicts
    sector_data["offers"] = [o if isinstance(o, dict) else o.model_dump() if hasattr(o, 'model_dump') else o for o in sector_data.get("offers", [])]
    sector_data["advantages"] = [a if isinstance(a, dict) else a.model_dump() if hasattr(a, 'model_dump') else a for a in sector_data.get("advantages", [])]
    
    await db.sectors.insert_one(sector_data)
    del sector_data["_id"]
    return sector_data

@api_router.put("/sectors/{sector_id}", dependencies=[Depends(require_admin)])
async def update_sector(sector_id: str, sector: SectorCreate):
    """Update a sector"""
    update_data = sector.model_dump()
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    update_data["offers"] = [o if isinstance(o, dict) else o.model_dump() if hasattr(o, 'model_dump') else o for o in update_data.get("offers", [])]
    update_data["advantages"] = [a if isinstance(a, dict) else a.model_dump() if hasattr(a, 'model_dump') else a for a in update_data.get("advantages", [])]
    
    result = await db.sectors.update_one(
        {"id": sector_id},
        {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Sector not found")
    return {"success": True}

@api_router.delete("/sectors/{sector_id}", dependencies=[Depends(require_admin)])
async def delete_sector(sector_id: str):
    """Delete a sector"""
    result = await db.sectors.delete_one({"id": sector_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Sector not found")
    return {"success": True}


# --- Blog Posts ---
class BlogPostCreate(BaseModel):
    slug: str
    title: str
    excerpt: str = ""
    content: str = ""  # HTML content
    hero_image: str = ""
    author: str = "Cosycasa"
    meta_title: str = ""
    meta_description: str = ""
    is_published: bool = True

@api_router.get("/blog")
async def get_blog_posts(request: Request, include_drafts: Optional[bool] = False):
    """Get all blog posts"""
    if include_drafts:
        await require_admin(request)
    query = {} if include_drafts else {"is_published": True}
    posts = await db.blog_posts.find(query, {"_id": 0}).sort("created_at", -1).to_list(100)
    return posts

@api_router.get("/blog/{slug}")
async def get_blog_post(slug: str):
    """Get single blog post by slug"""
    post = await db.blog_posts.find_one({"slug": slug}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Blog post not found")
    return post

@api_router.post("/blog", dependencies=[Depends(require_admin)])
async def create_blog_post(post: BlogPostCreate):
    """Create a new blog post"""
    existing = await db.blog_posts.find_one({"slug": post.slug})
    if existing:
        raise HTTPException(status_code=400, detail="A blog post with this slug already exists")
    post_data = post.model_dump()
    post_data["id"] = str(uuid.uuid4())
    post_data["created_at"] = datetime.now(timezone.utc).isoformat()
    post_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.blog_posts.insert_one(post_data)
    del post_data["_id"]
    return post_data

@api_router.put("/blog/{post_id}", dependencies=[Depends(require_admin)])
async def update_blog_post(post_id: str, post: BlogPostCreate):
    """Update a blog post"""
    update_data = post.model_dump()
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    result = await db.blog_posts.update_one(
        {"id": post_id},
        {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Blog post not found")
    return {"success": True}

@api_router.delete("/blog/{post_id}", dependencies=[Depends(require_admin)])
async def delete_blog_post(post_id: str):
    """Delete a blog post"""
    result = await db.blog_posts.delete_one({"id": post_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Blog post not found")
    return {"success": True}

@api_router.post("/blog/seed", dependencies=[Depends(require_admin)])
async def seed_blog_posts():
    """Seed initial blog posts from original CosyCasa content"""
    count = await db.blog_posts.count_documents({})
    if count > 0:
        return {"message": f"Blog already has {count} posts, skipping seed"}
    
    posts = [
        {
            "id": str(uuid.uuid4()),
            "slug": "conciergerie-cosycasa-a-porto-vecchio",
            "title": "Conciergerie CosyCasa à Porto Vecchio",
            "excerpt": "Cosy Casa Conciergerie Porto Vecchio vous propose un accompagnement sur mesure pour simplifier la gestion de vos locations saisonnières.",
            "content": "<p><strong>Cosy Casa</strong> Conciergerie Porto Vecchio vous propose un accompagnement sur mesure pour simplifier la gestion de vos locations saisonnières. Confiez l'organisation logistique à une équipe experte pour garantir à vos voyageurs un séjour fluide, haut de gamme et mémorable. Profitez d'une gestion locative professionnelle, alliant tranquillité d'esprit et performance optimale.</p><h2>Pourquoi choisir Cosy Casa pour votre gestion locative à Porto Vecchio</h2><p>Faire appel à Cosy Casa Conciergerie Porto Vecchio, c'est choisir une conciergerie haut de gamme spécialisée dans la gestion locative de courte durée. Porto Vecchio, perle du sud de la Corse, séduit par ses plages paradisiaques comme Palombaggia et Santa Giulia, sa citadelle animée et son ambiance méditerranéenne mêlant traditions corses et dolce vita.</p><p>Grâce à notre accompagnement personnalisé, votre bien gagne en visibilité et en rentabilité, tout en valorisant les atouts exceptionnels de Porto Vecchio.</p><h2>Évaluation de votre projet</h2><p>Avant toute mise en gestion locative, nous réalisons une évaluation complète et stratégique de votre projet. Cela comprend une analyse approfondie du marché local à Porto Vecchio ainsi qu'une étude détaillée des caractéristiques de votre logement. À partir de cette base, nous élaborons une stratégie tarifaire sur mesure, ajustée pour maximiser la rentabilité de votre location saisonnière.</p><h2>Une équipe dynamique et réactive</h2><p>Notre équipe est composée de professionnels passionnés par l'hospitalité et la gestion locative. Nous prenons le temps de comprendre vos attentes afin de vous proposer des solutions adaptées, efficaces et personnalisées. Notre priorité est votre satisfaction.</p><h2>Un réseau de partenaires</h2><p>Cosy Casa travaille en collaboration avec un réseau local de partenaires de confiance à Porto Vecchio. Qu'il s'agisse du ménage, de la blanchisserie ou de la maintenance, nous sélectionnons avec soin des prestataires fiables, expérimentés et soucieux de la qualité.</p><h2>Nos avantages</h2><p><strong>Gain de temps et d'argent</strong> — Notre modèle repose sur une gestion locative performante et une optimisation constante de vos revenus.</p><p><strong>Service simplifié</strong> — Nous prenons en charge l'ensemble du processus : rédaction des annonces, gestion des réservations, communication avec les voyageurs, accueil sur place.</p><p><strong>Engagement et responsabilité</strong> — Nous nous engageons à maintenir votre bien dans un état irréprochable pour offrir aux voyageurs un service de qualité.</p>",
            "hero_image": "https://images.unsplash.com/photo-1499793983690-e29da59ef1c2?w=1200&q=80",
            "author": "Cosycasa",
            "meta_title": "Conciergerie CosyCasa à Porto Vecchio - cosycasa",
            "meta_description": "Conciergerie CosyCasa à Porto Vecchio – Services haut de gamme pour propriétaires et voyageurs : gestion locative, accueil, ménage et assistance 7j/7.",
            "is_published": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        {
            "id": str(uuid.uuid4()),
            "slug": "conciergerie-cosy-casa-a-pinarello",
            "title": "Conciergerie Cosy Casa à Pinarello",
            "excerpt": "Cosy Casa Conciergerie Pinarello vous propose un accompagnement personnalisé pour simplifier la gestion locative de vos biens en courte durée.",
            "content": "<p><strong>Cosy Casa</strong> Conciergerie Pinarello vous propose un accompagnement personnalisé pour simplifier la gestion locative de vos biens en courte durée. Confiez l'organisation de vos locations saisonnières à une équipe expérimentée afin d'assurer à vos voyageurs un séjour fluide, haut de gamme et mémorable.</p><h2>Pourquoi choisir Cosy Casa à Pinarello</h2><p>Pinarello, petit joyau de la côte sud-est de la Corse, enchante par sa plage de sable fin bordée de pins et ses eaux turquoises. Ce cadre idyllique attire chaque année des voyageurs exigeants à la recherche d'authenticité et de sérénité.</p><p>Avec Cosy Casa, votre bien à Pinarello bénéficie d'une gestion optimisée alliant visibilité, rentabilité et satisfaction des voyageurs.</p>",
            "hero_image": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1200&q=80",
            "author": "Cosycasa",
            "meta_title": "Conciergerie Cosy Casa à Pinarello",
            "meta_description": "Conciergerie Cosy Casa Pinarello – Gestion locative premium en Corse du Sud. Accompagnement sur mesure pour propriétaires.",
            "is_published": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        {
            "id": str(uuid.uuid4()),
            "slug": "conciergerie-cosy-casa-a-corse",
            "title": "Conciergerie Cosy Casa en Corse",
            "excerpt": "Cosy Casa Conciergerie vous propose un accompagnement sur mesure pour la gestion locative de vos biens partout en Corse.",
            "content": "<p><strong>Cosy Casa</strong> Conciergerie vous propose un accompagnement sur mesure pour la gestion locative de vos biens en courte durée partout en Corse. Confiez l'organisation de votre location à une équipe expérimentée pour garantir à vos hôtes un séjour fluide et sans accroc.</p><h2>La Corse, destination d'exception</h2><p>L'Île de Beauté séduit par la diversité de ses paysages : plages paradisiaques, montagnes majestueuses, villages perchés et maquis embaumé. La Corse du Sud en particulier offre un cadre idéal pour la location saisonnière haut de gamme.</p><p>Cosy Casa met son expertise au service de votre bien pour en maximiser le potentiel locatif tout en offrant une expérience inoubliable à vos voyageurs.</p>",
            "hero_image": "https://images.unsplash.com/photo-1562883676-8c7feb83f09b?w=1200&q=80",
            "author": "Cosycasa",
            "meta_title": "Conciergerie Cosy Casa en Corse",
            "meta_description": "Conciergerie Cosy Casa en Corse – Gestion locative complète pour propriétaires. Services premium en Corse du Sud.",
            "is_published": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        {
            "id": str(uuid.uuid4()),
            "slug": "conciergerie-cosy-casa-a-lecci",
            "title": "Conciergerie Cosy Casa à Lecci",
            "excerpt": "Cosy Casa Conciergerie Lecci vous propose un accompagnement sur mesure pour la gestion locative de vos biens en courte durée.",
            "content": "<p><strong>Cosy Casa</strong> Conciergerie Lecci vous propose un accompagnement sur mesure pour la gestion locative de vos biens en courte durée. Confiez l'organisation de votre location à une équipe expérimentée pour garantir à vos hôtes un séjour fluide, agréable et sans accroc.</p><h2>Lecci, entre mer et maquis</h2><p>Lecci, commune voisine de Porto-Vecchio, offre un cadre de vie exceptionnel entre plages secrètes et collines boisées. Son authenticité et sa tranquillité en font une destination prisée des voyageurs en quête de nature préservée.</p><p>Avec Cosy Casa, bénéficiez d'un accompagnement complet pour transformer votre bien à Lecci en une location saisonnière performante et rentable.</p>",
            "hero_image": "https://images.unsplash.com/photo-1596394516093-501ba68a0ba6?w=1200&q=80",
            "author": "Cosycasa",
            "meta_title": "Conciergerie Cosy Casa à Lecci",
            "meta_description": "Conciergerie Cosy Casa Lecci – Gestion locative premium en Corse du Sud. Services sur mesure pour propriétaires.",
            "is_published": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
    ]
    
    await db.blog_posts.insert_many(posts)
    return {"message": f"Seeded {len(posts)} blog posts"}


# --- Partners (Carnet) ---
class PartnerCreate(BaseModel):
    title: str
    description: str = ""
    image: str = ""
    link: str = ""
    order: int = 0

@api_router.get("/partners")
async def get_partners():
    """Get all partners ordered by order field"""
    partners = await db.partners.find({}, {"_id": 0}).sort("order", 1).to_list(100)
    return partners

@api_router.post("/partners", dependencies=[Depends(require_admin)])
async def create_partner(partner: PartnerCreate):
    """Create a new partner"""
    partner_data = partner.model_dump()
    partner_data["id"] = str(uuid.uuid4())
    partner_data["created_at"] = datetime.now(timezone.utc).isoformat()
    partner_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.partners.insert_one(partner_data)
    del partner_data["_id"]
    return partner_data

@api_router.put("/partners/{partner_id}", dependencies=[Depends(require_admin)])
async def update_partner(partner_id: str, partner: PartnerCreate):
    """Update a partner"""
    update_data = partner.model_dump()
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    result = await db.partners.update_one({"id": partner_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Partner not found")
    return {"success": True}

@api_router.delete("/partners/{partner_id}", dependencies=[Depends(require_admin)])
async def delete_partner(partner_id: str):
    """Delete a partner"""
    result = await db.partners.delete_one({"id": partner_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Partner not found")
    return {"success": True}


# --- Blog Comments ---
class CommentCreate(BaseModel):
    post_slug: str
    author_name: str
    author_email: str
    author_website: str = ""
    content: str

@api_router.get("/blog/{slug}/comments")
async def get_blog_comments(slug: str):
    """Get approved comments for a blog post"""
    comments = await db.blog_comments.find(
        {"post_slug": slug, "is_approved": True},
        {"_id": 0}
    ).sort("created_at", -1).to_list(100)
    return comments

@api_router.post("/blog/{slug}/comments")
async def create_blog_comment(slug: str, comment: CommentCreate):
    """Submit a comment on a blog post"""
    post = await db.blog_posts.find_one({"slug": slug})
    if not post:
        raise HTTPException(status_code=404, detail="Blog post not found")
    comment_data = comment.model_dump()
    comment_data["id"] = str(uuid.uuid4())
    comment_data["post_slug"] = slug
    comment_data["is_approved"] = True  # Auto-approve for now
    comment_data["created_at"] = datetime.now(timezone.utc).isoformat()
    await db.blog_comments.insert_one(comment_data)
    del comment_data["_id"]
    return comment_data


# --- Properties ---
@api_router.get("/properties")
async def get_properties(
    request: Request,
    category: Optional[str] = None,
    city: Optional[str] = None,
    guests: Optional[int] = None,
    min_guests: Optional[int] = None,
    max_guests: Optional[int] = None,
    is_showcase: Optional[bool] = None,
    include_hidden: Optional[bool] = False
):
    """Get all properties with optional filters"""
    if include_hidden:
        await require_admin(request)  # hidden / off-mandate properties are admin-only
    query = {}

    # By default, only return active properties (for public site)
    # Admin can request all properties with include_hidden=true
    if not include_hidden:
        query["is_active"] = True
        query["fluxia_mandate"] = {"$ne": False}  # no publication without FLUXIA mandate

    if category:
        query["category"] = category
    if city:
        query["city"] = {"$regex": city, "$options": "i"}
    if guests:
        query["max_guests"] = {"$gte": guests}
    if min_guests is not None or max_guests is not None:
        guests_filter = {}
        if min_guests is not None:
            guests_filter["$gte"] = min_guests
        if max_guests is not None:
            guests_filter["$lte"] = max_guests
        query["max_guests"] = guests_filter
    if is_showcase is not None:
        query["is_showcase"] = is_showcase

    properties = await db.properties.find(query, {"_id": 0}).to_list(100)
    return {"properties": properties, "total": len(properties)}

@api_router.get("/properties/{property_id}")
async def get_property(property_id: str):
    """Get single property by ID"""
    property_data = await db.properties.find_one(
        {"id": property_id, "is_active": True, "fluxia_mandate": {"$ne": False}},
        {"_id": 0}
    )
    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")
    return property_data

@api_router.post("/properties", response_model=Property, dependencies=[Depends(require_admin)])
async def create_property(property_data: PropertyCreate):
    """Create a new property"""
    property_obj = Property(**property_data.model_dump())
    doc = property_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['updated_at'] = doc['updated_at'].isoformat()
    
    await db.properties.insert_one(doc)
    return property_obj

@api_router.put("/properties/{property_id}", dependencies=[Depends(require_admin)])
async def update_property(property_id: str, updates: Dict[str, Any]):
    """Update a property"""
    updates["updated_at"] = datetime.now(timezone.utc).isoformat()
    updates["custom_fields"] = True

    result = await db.properties.update_one(
        {"id": property_id},
        {"$set": updates}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Property not found")
    
    return {"success": True, "message": "Property updated"}

@api_router.delete("/properties/{property_id}", dependencies=[Depends(require_admin)])
async def delete_property(property_id: str):
    """Soft delete a property"""
    result = await db.properties.update_one(
        {"id": property_id},
        {"$set": {"is_active": False, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Property not found")
    
    return {"success": True, "message": "Property deleted"}

# --- Availability & Pricing ---
@api_router.get("/properties/{property_id}/availability")
async def get_property_availability(
    property_id: str,
    from_date: str,
    to_date: str
):
    """Get availability calendar for a property with blocked dates from Beds24"""
    property_data = await db.properties.find_one(
        {"id": property_id, "is_active": True, "fluxia_mandate": {"$ne": False}},
        {"_id": 0}
    )
    
    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")
    
    if property_data.get("is_showcase"):
        return {
            "property_id": property_id,
            "is_showcase": True,
            "message": "This property requires direct contact for availability",
            "blocked_dates": [],
            "available": False
        }
    
    beds24_id = property_data.get("beds24_id")
    beds24_room_id = property_data.get("beds24_room_id")
    blocked_dates = []
    
    if beds24_id and beds24_room_id:
        # Use the stored room_id directly for calendar lookup
        logger.info(f"Fetching calendar for room {beds24_room_id} (property {beds24_id})")
        
        calendar_response = await beds24_service.get_calendar(str(beds24_room_id), from_date, to_date)
        calendar_data = calendar_response.get("data", [])
        
        # Parse calendar data - Beds24 returns date ranges, not individual dates
        for room_data in calendar_data:
            calendar_entries = room_data.get("calendar", [])
            
            for entry in calendar_entries:
                # Each entry has from/to date range and numAvail
                entry_from = entry.get("from")
                entry_to = entry.get("to")
                num_avail = entry.get("numAvail", 1)
                
                # If numAvail is 0, all dates in this range are blocked
                if num_avail == 0 and entry_from:
                    # Generate all dates in the range
                    from datetime import datetime, timedelta
                    start = datetime.strptime(entry_from, "%Y-%m-%d")
                    end = datetime.strptime(entry_to or entry_from, "%Y-%m-%d")
                    
                    current = start
                    while current <= end:
                        date_str = current.strftime("%Y-%m-%d")
                        if date_str not in blocked_dates:
                            blocked_dates.append(date_str)
                        current += timedelta(days=1)
        
        return {
            "property_id": property_id,
            "beds24_id": beds24_id,
            "beds24_room_id": beds24_room_id,
            "from_date": from_date,
            "to_date": to_date,
            "blocked_dates": sorted(blocked_dates),
            "calendar_raw": calendar_data[:5],  # Sample for debugging
            "available": True
        }
    
    # Property not connected to Beds24 - all dates available
    return {
        "property_id": property_id,
        "from_date": from_date,
        "to_date": to_date,
        "blocked_dates": [],
        "available": True,
        "note": "Property not connected to Beds24 - availability not synced"
    }

@api_router.post("/properties/{property_id}/price-quote")
async def get_price_quote(property_id: str, check: AvailabilityCheck):
    """Get price quote for specific dates - checks availability first"""
    property_data = await db.properties.find_one(
        {"id": property_id, "is_active": True, "fluxia_mandate": {"$ne": False}},
        {"_id": 0}
    )
    
    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")
    
    if property_data.get("is_showcase"):
        return PriceQuote(
            available=False,
            nights=0,
            message="This property requires direct contact for pricing"
        )
    
    # Calculate nights
    from_dt = datetime.strptime(check.check_in, "%Y-%m-%d")
    to_dt = datetime.strptime(check.check_out, "%Y-%m-%d")
    nights = (to_dt - from_dt).days
    
    if nights <= 0:
        return PriceQuote(
            available=False,
            nights=0,
            message="Invalid date range"
        )
    
    beds24_id = property_data.get("beds24_id")
    room_id = property_data.get("beds24_room_id")
    
    if beds24_id and room_id:
        # Use the room_id directly for availability and pricing
        
        # First check availability via calendar
        calendar = await beds24_service.get_calendar(room_id, check.check_in, check.check_out)
        calendar_data = calendar.get("data", [])
        
        # Check if any date in range is blocked
        is_available = True
        for day_data in calendar_data:
            if day_data.get("numAvail", 1) == 0 or day_data.get("closed", False):
                is_available = False
                break
        
        if not is_available:
            return PriceQuote(
                available=False,
                nights=nights,
                currency=property_data.get("currency", "EUR"),
                message="Dates not available"
            )
        
        # Get price offers
        offers = await beds24_service.get_offers(
            room_id,
            check.check_in,
            check.check_out,
            check.guests
        )
        
        logger.info(f"Beds24 offers response for room {room_id}: {offers}")
        
        if offers.get("data"):
            offer_data = offers.get("data", [])
            if isinstance(offer_data, list) and len(offer_data) > 0:
                room_offer = offer_data[0]
                # Structure Beds24: data[0].offers[0].price
                offers_list = room_offer.get("offers", [])
                total_price = offers_list[0].get("price", 0) if offers_list else 0
            else:
                total_price = 0

            if total_price > 0:
                return PriceQuote(
                    available=True,
                    total_price=total_price,
                    currency=property_data.get("currency", "EUR"),
                    nights=nights,
                    price_per_night=total_price / nights if nights > 0 else 0,
                    cleaning_fee=property_data.get("cleaning_fee"),
                    security_deposit=property_data.get("security_deposit"),
                )
        
        # Try to get prices from calendar with BeyondPricing
        daily_prices = await beds24_service.get_daily_prices(room_id, check.check_in, check.check_out)
        if daily_prices.get("data"):
            calendar_data = daily_prices.get("data", [])
            if isinstance(calendar_data, list) and len(calendar_data) > 0:
                room_data = calendar_data[0]
                calendar = room_data.get("calendar", [])
                
                # Calculate total from daily prices
                total_price = 0
                price_per_night = 0
                
                for day in calendar:
                    # price1 is the primary price from BeyondPricing (per night)
                    day_price = day.get("price1") or day.get("price") or 0
                    if day_price > 0:
                        # Calculate number of days in this price range
                        from_date = day.get("from")
                        to_date = day.get("to")
                        if from_date and to_date:
                            range_start = datetime.strptime(from_date, "%Y-%m-%d")
                            range_end = datetime.strptime(to_date, "%Y-%m-%d")
                            # "to" est inclusif dans Beds24 → +1 jour
                            # on cap au checkout car ce jour ne compte pas comme nuit
                            effective_end = min(range_end + timedelta(days=1), to_dt)
                            days_in_range = (effective_end - range_start).days
                            if days_in_range <= 0:
                                days_in_range = 1
                            total_price += day_price * days_in_range
                            price_per_night = day_price
                        else:
                            total_price += day_price
                            price_per_night = day_price
                
                if total_price > 0:
                    return PriceQuote(
                        available=True,
                        total_price=total_price,
                        currency=property_data.get("currency", "EUR"),
                        nights=nights,
                        price_per_night=price_per_night,
                        cleaning_fee=property_data.get("cleaning_fee"),
                        security_deposit=property_data.get("security_deposit"),
                    )
    
    # Fallback to base price (for properties not connected to Beds24 or if API fails)
    base_price = property_data.get("price_from") or 150  # Use 150 if price_from is None or 0
    total = base_price * nights
    
    return PriceQuote(
        available=True,
        total_price=total,
        currency=property_data.get("currency", "EUR"),
        nights=nights,
        price_per_night=base_price,
        cleaning_fee=property_data.get("cleaning_fee"),
        security_deposit=property_data.get("security_deposit"),
    )

# --- Bookings ---
@api_router.post("/bookings")
async def create_booking(booking: BookingRequest, background_tasks: BackgroundTasks):
    """
    Generate a payment URL for Beds24.
    The booking and date blocking only happens AFTER successful payment on Beds24/Stripe.
    This ensures no dates are blocked without payment.
    """
    property_data = await db.properties.find_one(
        {"id": booking.property_id, "is_active": True, "fluxia_mandate": {"$ne": False}},
        {"_id": 0}
    )
    
    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")
    
    if property_data.get("is_showcase"):
        raise HTTPException(
            status_code=400,
            detail="This property cannot be booked online. Please contact us."
        )
    
    beds24_id = property_data.get("beds24_id")
    beds24_room_id = property_data.get("beds24_room_id")
    
    if not beds24_id or not beds24_room_id:
        raise HTTPException(
            status_code=400,
            detail="This property is not configured for online booking"
        )
    
    # Save booking intent locally with "pending" status
    # This is just for tracking - NO reservation is created in Beds24 yet
    booking_obj = Booking(
        property_id=booking.property_id,
        check_in=booking.check_in,
        check_out=booking.check_out,
        guests=booking.guests,
        num_adult=booking.num_adult,
        num_child=booking.num_child,
        guest_name=booking.guest_name,
        guest_email=booking.guest_email,
        guest_phone=booking.guest_phone,
        special_requests=booking.special_requests,
        total_price=booking.total_price,
        currency=booking.currency,
        status="pending"  # Will be updated by Beds24 webhook after payment
    )
    
    # Save to MongoDB as pending intent
    doc = booking_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.bookings.insert_one(doc)
    
    logger.info(f"Booking intent saved: {booking_obj.id} - redirecting to Beds24 payment")
    
    # Build Beds24 booking page URL with pre-filled guest info
    # The booking is ONLY created in Beds24 after successful payment
    # Parameters:
    # - propid: Property ID in Beds24
    # - roomid: Room type ID
    # - checkin/checkout: Dates in YYYY-MM-DD format
    # - numadult: Number of guests
    # - firstname, lastname, email, phone: Guest info (pre-filled)
    # - g=st: Stripe payment only
    # - pc=100: Require 100% payment upfront
    
    from urllib.parse import urlencode, quote
    
    # Split guest name into first/last
    name_parts = booking.guest_name.strip().split(' ', 1)
    first_name = name_parts[0] if name_parts else ''
    last_name = name_parts[1] if len(name_parts) > 1 else ''
    
    # Build the Beds24 booking URL
    # This URL opens Beds24's booking page with payment - reservation only created after payment
    booking_params = {
        'propid': beds24_id,
        'roomid': beds24_room_id,
        'checkin': booking.check_in,
        'checkout': booking.check_out,
        'numadult': booking.num_adult,
        'numchild': booking.num_child,
        'firstname': first_name,
        'lastname': last_name,
        'email': booking.guest_email,
        'phone': booking.guest_phone or '',
        'notes': booking.special_requests or '',
        'g': 'st',  # Stripe gateway only
        'pc': str(effective_deposit_percent(booking.check_in))  # deposit % collected now
    }
    
    payment_url = f"https://beds24.com/booking2.php?{urlencode(booking_params)}"
    
    return {
        "success": True,
        "booking_id": booking_obj.id,
        "beds24_booking_id": None,  # Will be set after payment via webhook
        "status": "pending",
        "payment_url": payment_url,
        "message": "Redirecting to secure payment. Reservation will be confirmed after payment."
    }


@api_router.get("/bookings/{booking_id}")
async def get_booking(booking_id: str):
    """Get booking details"""
    booking = await db.bookings.find_one({"id": booking_id}, {"_id": 0})
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


@api_router.post("/bookings/consent")
async def record_booking_consent(consent: BookingConsentCreate, http_request: Request):
    """Store the guest's acceptance of the CGV / direct-booking contract.

    Required by the FLUXIA note d'information (§3): the conciergerie must keep
    proof that the contract and CGV were accepted before payment.
    """
    property_data = await db.properties.find_one(
        {"id": consent.property_id, "is_active": True, "fluxia_mandate": {"$ne": False}},
        {"_id": 0, "id": 1, "name": 1, "beds24_id": 1, "beds24_room_id": 1}
    )
    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")

    if consent.cgv_version != CGV_VERSION:
        raise HTTPException(
            status_code=409,
            detail="Les conditions générales ont été mises à jour. Veuillez recharger la page."
        )

    doc = {
        "id": str(uuid.uuid4()),
        "property_id": consent.property_id,
        "property_name": property_data.get("name"),
        "beds24_id": property_data.get("beds24_id"),
        "beds24_room_id": property_data.get("beds24_room_id"),
        "check_in": consent.check_in,
        "check_out": consent.check_out,
        "guests": consent.guests,
        "children": consent.children,
        "total_price": consent.total_price,
        "currency": consent.currency,
        "deposit_percent": consent.deposit_percent,
        "language": consent.language,
        "cgv_version": consent.cgv_version,
        "ip": _get_client_ip(http_request),
        "user_agent": http_request.headers.get("user-agent", "")[:512],
        "accepted_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.booking_consents.insert_one(doc)
    logger.info(
        f"CGV consent recorded {doc['id']} for {consent.property_id} "
        f"{consent.check_in}→{consent.check_out} ({consent.total_price} {consent.currency})"
    )
    return {"success": True, "consent_id": doc["id"], "accepted_at": doc["accepted_at"]}

@api_router.post("/properties/{property_id}/booking-url")
async def generate_booking_url(property_id: str, request: dict):
    """
    Generate Beds24 booking page URL with pre-filled data.
    This redirects to Beds24's hosted booking page which handles Stripe payment.
    """
    property_data = await db.properties.find_one(
        {"id": property_id},
        {"_id": 0}
    )
    
    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")
    
    beds24_id = property_data.get("beds24_id")
    if not beds24_id:
        raise HTTPException(
            status_code=400,
            detail="This property is not connected to Beds24. Please contact us to book."
        )
    
    # Get parameters
    check_in = request.get("check_in", "")
    check_out = request.get("check_out", "")
    guests = request.get("guests", 2)
    first_name = request.get("first_name", "")
    last_name = request.get("last_name", "")
    email = request.get("email", "")
    phone = request.get("phone", "")
    
    # Build Beds24 booking URL with parameters
    # https://beds24.com/booking2.php?propid=XXX&checkin=YYYY-MM-DD&checkout=YYYY-MM-DD
    base_url = f"https://beds24.com/booking2.php"
    
    params = {
        "propid": beds24_id,
    }
    
    # Add optional parameters
    if check_in:
        params["checkin"] = check_in
    if check_out:
        params["checkout"] = check_out
    if guests:
        params["numadult"] = guests
    if first_name:
        params["firstname"] = first_name
    if last_name:
        params["lastname"] = last_name
    if email:
        params["email"] = email
    if phone:
        params["phone"] = phone
    
    # Build query string
    query_string = "&".join([f"{k}={v}" for k, v in params.items()])
    booking_url = f"{base_url}?{query_string}"
    
    return {
        "success": True,
        "booking_url": booking_url,
        "property_name": property_data.get("name"),
        "beds24_id": beds24_id,
        "payment_enabled": property_data.get("payment_settings", {}).get("gateways", {}).get("stripe", {}).get("type") == "enable"
    }

@api_router.get("/properties/{property_id}/beds24-details")
async def get_beds24_property_details(property_id: str):
    """
    Get full Beds24 details for a property including amenities, payment settings, etc.
    """
    property_data = await db.properties.find_one(
        {"id": property_id},
        {"_id": 0}
    )
    
    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")
    
    beds24_id = property_data.get("beds24_id")
    
    return {
        "success": True,
        "property_id": property_id,
        "beds24_id": beds24_id,
        "beds24_room_id": property_data.get("beds24_room_id"),
        "name": property_data.get("name"),
        "amenities": property_data.get("amenities", []),
        "feature_codes": property_data.get("feature_codes", []),
        "min_stay": property_data.get("min_stay"),
        "max_stay": property_data.get("max_stay"),
        "security_deposit": property_data.get("security_deposit"),
        "cleaning_fee": property_data.get("cleaning_fee"),
        "check_in_start": property_data.get("check_in_start"),
        "check_in_end": property_data.get("check_in_end"),
        "check_out_end": property_data.get("check_out_end"),
        "booking_url": property_data.get("booking_url"),
        "payment_settings": property_data.get("payment_settings"),
        "templates": property_data.get("templates"),
        "is_beds24_connected": beds24_id is not None,
        "has_stripe_enabled": property_data.get("payment_settings", {}).get("gateways", {}).get("stripe", {}).get("type") == "enable"
    }

@api_router.get("/properties/{property_id}/daily-prices")
async def get_property_daily_prices(property_id: str, from_date: str, to_date: str):
    """Get daily prices from Beds24 for a property"""
    property_data = await db.properties.find_one(
        {"id": property_id},
        {"_id": 0}
    )
    
    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")
    
    room_id = property_data.get("beds24_room_id")
    if not room_id:
        raise HTTPException(status_code=400, detail="Property not connected to Beds24")
    
    daily_prices = await beds24_service.get_daily_prices(room_id, from_date, to_date)
    
    return {
        "property_id": property_id,
        "room_id": room_id,
        "from_date": from_date,
        "to_date": to_date,
        "beds24_response": daily_prices
    }

@api_router.get("/debug/beds24-raw/{room_id}", dependencies=[Depends(require_admin)])
async def debug_beds24_raw(room_id: str, arrival: str, departure: str):
    """Debug endpoint to see raw Beds24 API responses"""
    results = {}
    
    # Calendar avec includePrices, includeLinkedPrices, includeChannels
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                "https://api.beds24.com/v2/inventory/rooms/calendar",
                headers=await beds24_service._get_headers(),
                params={
                    "roomId": room_id,
                    "startDate": arrival,
                    "endDate": departure,
                    "includePrices": "true",
                    "includeLinkedPrices": "true",
                    "includeChannels": "true",
                    "includeNumAvail": "true",
                    "includeAvailability": "true"
                }
            )
            results["calendar_prices"] = {"status": response.status_code, "data": response.json() if response.status_code == 200 else response.text}
    except Exception as e:
        results["calendar_prices"] = {"error": str(e)}
    
    return results

# --- Contact ---
@api_router.post("/contact")
async def submit_contact(contact: ContactRequestCreate, background_tasks: BackgroundTasks):
    """Submit a contact request"""
    contact_obj = ContactRequest(**contact.model_dump())
    
    doc = contact_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.contact_requests.insert_one(doc)
    
    # Send email notification in background
    background_tasks.add_task(
        send_contact_notification,
        contact.name,
        contact.email,
        contact.subject,
        contact.message,
        contact.phone
    )
    
    return {
        "success": True,
        "message": "Your message has been sent. We will contact you shortly."
    }

# --- Beds24 Sync ---
@api_router.post("/sync/beds24/images", dependencies=[Depends(require_admin)])
async def sync_beds24_images():
    """Sync images from Beds24 for all properties"""
    # Get all properties with beds24_id
    properties = await db.properties.find(
        {"beds24_id": {"$ne": None}},
        {"_id": 0, "id": 1, "beds24_id": 1, "name": 1}
    ).to_list(100)
    
    updated = 0
    for prop in properties:
        beds24_id = prop.get("beds24_id")
        if beds24_id:
            images = await beds24_service.get_property_images(beds24_id)
            if images:
                await db.properties.update_one(
                    {"beds24_id": beds24_id},
                    {"$set": {"images": images, "updated_at": datetime.now(timezone.utc).isoformat()}}
                )
                updated += 1
                logger.info(f"Updated images for {prop.get('name')}: {len(images)} images")
    
    return {"success": True, "updated": updated, "total": len(properties)}

@api_router.put("/properties/{property_id}/images", dependencies=[Depends(require_admin)])
async def update_property_images(property_id: str, images: List[str]):
    """Update property images"""
    result = await db.properties.update_one(
        {"$or": [{"id": property_id}, {"beds24_id": property_id}]},
        {"$set": {"images": images, "custom_fields": True, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Property not found")
    
    return {"success": True, "message": "Images updated", "count": len(images)}

@api_router.put("/properties/{property_id}/category", dependencies=[Depends(require_admin)])
async def update_property_category(property_id: str, category: str):
    """Update property category"""
    valid_categories = ["bedrooms_1_2", "bedrooms_3_4", "bedrooms_5plus"]
    if category not in valid_categories:
        raise HTTPException(status_code=400, detail=f"Invalid category. Must be one of: {valid_categories}")

    result = await db.properties.update_one(
        {"$or": [{"id": property_id}, {"beds24_id": property_id}]},
        {"$set": {"category": category, "custom_fields": True, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Property not found")
    
    return {"success": True, "message": f"Category updated to {category}"}

@api_router.get("/sync/beds24/properties", dependencies=[Depends(require_admin)])
async def get_beds24_properties_raw():
    """Get raw properties from Beds24 API for debugging"""
    properties = await beds24_service.get_properties()
    return {"properties": properties, "count": len(properties)}

@api_router.post("/init-demo-data", dependencies=[Depends(require_admin)])
async def init_demo_data():
    """Initialize demo properties for display"""
    demo_properties = [
        {
            "id": "villa-mare-1",
            "beds24_id": None,
            "name": "Villa Mare Vista",
            "slug": "villa-mare-vista",
            "description": {
                "fr": "Une villa d'exception perchée sur les hauteurs de Porto-Vecchio, offrant une vue panoramique à 180° sur la mer Méditerranée et les îles de Sardaigne.\n\nCette propriété de prestige allie le charme authentique de l'architecture corse à un confort moderne de haut standing.",
                "en": "An exceptional villa perched on the heights of Porto-Vecchio, offering a 180° panoramic view of the Mediterranean Sea and the Sardinian islands.",
                "es": "Una villa excepcional encaramada en las alturas de Porto-Vecchio, que ofrece una vista panorámica de 180° del mar Mediterráneo.",
                "it": "Una villa eccezionale arroccata sulle alture di Porto-Vecchio, che offre una vista panoramica a 180° sul Mar Mediterraneo."
            },
            "short_description": {
                "fr": "Villa d'exception avec vue mer panoramique à 180°",
                "en": "Exceptional villa with 180° panoramic sea view",
                "es": "Villa excepcional con vista panorámica al mar de 180°",
                "it": "Villa eccezionale con vista panoramica sul mare a 180°"
            },
            "location": "Porto-Vecchio",
            "city": "Porto-Vecchio",
            "category": "vue_mer",
            "images": [
                "https://images.unsplash.com/photo-1747512281554-1e259aab3cd2?w=1200",
                "https://images.unsplash.com/photo-1758548157747-285c7012db5b?w=1200",
                "https://images.unsplash.com/photo-1766603636578-1da99a6dd236?w=1200"
            ],
            "max_guests": 8,
            "bedrooms": 4,
            "bathrooms": 3,
            "amenities": ["Piscine", "Vue mer", "Climatisation", "WiFi", "Parking", "Cuisine équipée"],
            "price_from": 450,
            "currency": "EUR",
            "is_showcase": False,
            "is_active": True,
            "coordinates": {"lat": 41.5917, "lng": 9.2794}
        },
        {
            "id": "casa-palombaggia-1",
            "beds24_id": None,
            "name": "Casa Palombaggia",
            "slug": "casa-palombaggia",
            "description": {
                "fr": "À quelques pas de la célèbre plage de Palombaggia, cette villa contemporaine vous offre le meilleur de la Corse du Sud. Les eaux turquoise de l'une des plus belles plages de Méditerranée sont à portée de main.",
                "en": "Just steps from the famous Palombaggia beach, this contemporary villa offers you the best of Southern Corsica.",
                "es": "A pocos pasos de la famosa playa de Palombaggia, esta villa contemporánea le ofrece lo mejor del sur de Córcega.",
                "it": "A pochi passi dalla famosa spiaggia di Palombaggia, questa villa contemporanea vi offre il meglio della Corsica del Sud."
            },
            "short_description": {
                "fr": "À 2 minutes à pied de la plage de Palombaggia",
                "en": "2-minute walk to Palombaggia beach",
                "es": "A 2 minutos a pie de la playa de Palombaggia",
                "it": "A 2 minuti a piedi dalla spiaggia di Palombaggia"
            },
            "location": "Palombaggia",
            "city": "Porto-Vecchio",
            "category": "plage_a_pieds",
            "images": [
                "https://images.unsplash.com/photo-1567525078525-cdae8c7f25c5?w=1200",
                "https://images.unsplash.com/photo-1766928102073-789c1ec6c2da?w=1200"
            ],
            "max_guests": 6,
            "bedrooms": 3,
            "bathrooms": 2,
            "amenities": ["Terrasse", "Jardin", "Parking", "WiFi", "Barbecue"],
            "price_from": 350,
            "currency": "EUR",
            "is_showcase": False,
            "is_active": True,
            "coordinates": {"lat": 41.5125, "lng": 9.3167}
        },
        {
            "id": "villa-pieds-eau-1",
            "beds24_id": None,
            "name": "Villa Pieds dans l'Eau",
            "slug": "villa-pieds-dans-leau",
            "description": {
                "fr": "Le luxe ultime: accès direct à la mer depuis votre terrasse. Cette villa exceptionnelle vous offre une expérience unique avec un accès privatif à une crique de sable fin. Le rêve méditerranéen incarné.",
                "en": "Ultimate luxury: direct sea access from your terrace. This exceptional villa offers you a unique experience with private access to a fine sand cove.",
                "es": "El lujo supremo: acceso directo al mar desde su terraza. Esta villa excepcional le ofrece una experiencia única.",
                "it": "Il lusso supremo: accesso diretto al mare dalla vostra terrazza. Questa villa eccezionale vi offre un'esperienza unica."
            },
            "short_description": {
                "fr": "Accès privatif à la mer et ponton privé",
                "en": "Private sea access and private jetty",
                "es": "Acceso privado al mar y muelle privado",
                "it": "Accesso privato al mare e pontile privato"
            },
            "location": "Bonifacio",
            "city": "Bonifacio",
            "category": "pieds_dans_eau",
            "images": [
                "https://images.unsplash.com/photo-1662320281809-f03a655bc42f?w=1200",
                "https://images.unsplash.com/photo-1768424694845-edc1bab43419?w=1200"
            ],
            "max_guests": 10,
            "bedrooms": 5,
            "bathrooms": 4,
            "amenities": ["Piscine", "Accès mer", "Jacuzzi", "Climatisation", "Bateau", "Personnel"],
            "price_from": 800,
            "currency": "EUR",
            "is_showcase": False,
            "is_active": True,
            "coordinates": {"lat": 41.3875, "lng": 9.1583}
        },
        {
            "id": "domaine-exclusif-1",
            "beds24_id": None,
            "name": "Domaine Exclusif",
            "slug": "domaine-exclusif",
            "description": {
                "fr": "Un domaine privé exceptionnel niché sur les hauteurs de Calvi. Cette propriété unique offre une intimité absolue et des prestations dignes des plus grands palaces. Disponible sur demande uniquement.",
                "en": "An exceptional private estate nestled on the heights of Calvi. This unique property offers absolute privacy and services worthy of the finest palaces.",
                "es": "Una finca privada excepcional enclavada en las alturas de Calvi. Esta propiedad única ofrece privacidad absoluta.",
                "it": "Una tenuta privata eccezionale incastonata sulle alture di Calvi. Questa proprietà unica offre privacy assoluta."
            },
            "short_description": {
                "fr": "Domaine privé de prestige - Sur demande",
                "en": "Prestigious private estate - On request",
                "es": "Finca privada de prestigio - Bajo petición",
                "it": "Tenuta privata di prestigio - Su richiesta"
            },
            "location": "Calvi",
            "city": "Calvi",
            "category": "vue_mer",
            "images": [
                "https://images.unsplash.com/photo-1766603636578-1da99a6dd236?w=1200"
            ],
            "max_guests": 12,
            "bedrooms": 6,
            "bathrooms": 5,
            "amenities": ["Piscine", "Tennis", "Personnel de maison", "Héliport", "Spa"],
            "price_from": None,
            "currency": "EUR",
            "is_showcase": True,
            "is_active": True,
            "coordinates": {"lat": 42.5667, "lng": 8.7583}
        },
        {
            "id": "villa-santa-giulia-1",
            "beds24_id": None,
            "name": "Villa Santa Giulia",
            "slug": "villa-santa-giulia",
            "description": {
                "fr": "Face au lagon turquoise de Santa Giulia, cette villa moderne offre un cadre idyllique pour des vacances en famille ou entre amis. La plage de sable blanc n'est qu'à quelques minutes à pied.",
                "en": "Facing the turquoise lagoon of Santa Giulia, this modern villa offers an idyllic setting for family or friends vacations.",
                "es": "Frente a la laguna turquesa de Santa Giulia, esta villa moderna ofrece un entorno idílico.",
                "it": "Di fronte alla laguna turchese di Santa Giulia, questa villa moderna offre un ambiente idilliaco."
            },
            "short_description": {
                "fr": "Vue sur le lagon de Santa Giulia, plage à 3 min",
                "en": "View of Santa Giulia lagoon, beach 3 min away",
                "es": "Vista de la laguna de Santa Giulia, playa a 3 min",
                "it": "Vista sulla laguna di Santa Giulia, spiaggia a 3 min"
            },
            "location": "Santa Giulia",
            "city": "Porto-Vecchio",
            "category": "plage_a_pieds",
            "images": [
                "https://images.unsplash.com/photo-1744271688484-f0fa9dabf4b4?w=1200"
            ],
            "max_guests": 8,
            "bedrooms": 4,
            "bathrooms": 3,
            "amenities": ["Piscine", "Vue mer", "Terrasse", "WiFi", "Climatisation"],
            "price_from": 400,
            "currency": "EUR",
            "is_showcase": False,
            "is_active": True,
            "coordinates": {"lat": 41.5083, "lng": 9.2750}
        }
    ]
    
    inserted = 0
    for prop in demo_properties:
        existing = await db.properties.find_one({"id": prop["id"]})
        if not existing:
            prop["created_at"] = datetime.now(timezone.utc).isoformat()
            prop["updated_at"] = datetime.now(timezone.utc).isoformat()
            await db.properties.insert_one(prop)
            inserted += 1
    
    return {"success": True, "inserted": inserted, "total": len(demo_properties)}

@api_router.post("/sync/beds24", dependencies=[Depends(require_admin)])
async def sync_beds24_properties():
    """Sync properties from Beds24 with full data"""
    beds24_properties = await beds24_service.get_properties()
    
    logger.info(f"Got {len(beds24_properties)} properties from Beds24 API")
    
    synced = 0
    updated = 0
    properties_list = []
    
    # Feature code to human readable mapping
    FEATURE_LABELS = {
        'WIFI': 'WiFi', 'AIR_CONDITIONING': 'Climatisation', 'HEATING': 'Chauffage',
        'KITCHEN': 'Cuisine équipée', 'DISHWASHER': 'Lave-vaisselle', 'WASHER': 'Lave-linge',
        'DRYER': 'Sèche-linge', 'REFRIGERATOR': 'Réfrigérateur', 'FREEZER': 'Congélateur',
        'MICROWAVE': 'Micro-ondes', 'OVEN': 'Four', 'COFFEE_MAKER': 'Machine à café',
        'KETTLE': 'Bouilloire', 'TOASTER': 'Grille-pain', 'TV': 'Télévision',
        'POOL': 'Piscine', 'POOL_HEATED': 'Piscine chauffée', 'GARDEN': 'Jardin',
        'PARKING': 'Parking', 'PARKING_INCLUDED': 'Parking inclus', 'PARKING_POSSIBLE': 'Parking possible',
        'BALCONY': 'Balcon', 'DECK_PATIO_UNCOVERED': 'Terrasse', 'OUTDOOR_FURNITURE': 'Mobilier extérieur',
        'BEACH_FRONT': 'Front de mer', 'LINENS': 'Linge de maison', 'TOWELS': 'Serviettes',
        'HAIR_DRYER': 'Sèche-cheveux', 'IRON_BOARD': 'Fer à repasser', 'HANGERS': 'Cintres',
        'CLOSET': 'Penderie', 'SMOKE_DETECTOR': 'Détecteur de fumée', 'GAMES': 'Jeux',
        'HIGHCHAIR': 'Chaise haute', 'BED_CRIB': 'Lit bébé', 'PACK_N_PLAY_TRAVEL_CRIB': 'Lit parapluie',
        'PRIVATE_ENTRANCE': 'Entrée privée', 'FAN_PORTABLE': 'Ventilateur', 'WATER_HOT': 'Eau chaude',
        'PETS_NOT_ALLOWED': 'Animaux non admis', 'SMOKING_NOT_ALLOWED': 'Non-fumeur',
        'CLEANING_BEFORE_CHECKOUT': 'Ménage inclus', 'LONG_TERM_RENTERS': 'Location longue durée',
        'BATHROOM_FULL': 'Salle de bain complète', 'GLASSES_WINE': 'Verres à vin',
        'DISHES_UTENSILS': 'Vaisselle et ustensiles', 'BAKING_SHEET': 'Plaque de cuisson',
        'EXTRA_PILLOWS_BLANKETS': 'Oreillers et couvertures supplémentaires',
        'LUGGAGE_DROPOFF': 'Dépôt de bagages', 'CLOTHES_DRYINGRACK': 'Étendoir à linge'
    }
    
    for b24_prop in beds24_properties:
        beds24_id = str(b24_prop.get("id"))
        existing = await db.properties.find_one(
            {"beds24_id": beds24_id},
            {"_id": 0}
        )
        
        # Extract room info if available
        rooms = b24_prop.get("roomTypes", [])
        max_guests = 4
        bedrooms = 1
        bathrooms = 1
        min_stay = None
        max_stay = None
        security_deposit = None
        cleaning_fee = None
        price_from = None
        room_id = None
        feature_codes_raw = []
        room_templates = {}
        
        # Get data from first room type (main listing)
        if rooms:
            room = rooms[0]
            room_id = str(room.get("id"))
            max_guests = room.get("maxPeople", 4) or 4
            min_stay = room.get("minStay")
            max_stay = room.get("maxStay")
            security_deposit = room.get("securityDeposit")
            cleaning_fee = room.get("cleaningFee")
            price_from = room.get("minPrice") or room.get("rackRate")
            
            logger.info(f"Property {beds24_id}: room_id={room_id}, min_stay={min_stay}, security={security_deposit}")
            
            # Get feature codes (amenities)
            raw_features = room.get("featureCodes", [])
            logger.info(f"Property {beds24_id}: featureCodes count={len(raw_features)}")
            for feat in raw_features:
                if isinstance(feat, list):
                    feature_codes_raw.extend(feat)
                else:
                    feature_codes_raw.append(feat)
            
            # Get room templates (can contain descriptions)
            room_templates = room.get("templates", {})
            
            # Count bedrooms from feature codes
            bedroom_count = sum(1 for f in raw_features if isinstance(f, list) and 'BEDROOM' in f)
            if bedroom_count > 0:
                bedrooms = bedroom_count

            # Count bathrooms from feature codes (BATHROOM_FULL, BATHROOM_HALF, etc.)
            bathroom_count = sum(
                1 for f in raw_features
                if isinstance(f, list) and any(isinstance(c, str) and 'BATHROOM' in c for c in f)
            )
            if bathroom_count > 0:
                bathrooms = bathroom_count

        # Convert feature codes to readable amenities
        amenities = []
        for code in feature_codes_raw:
            if code in FEATURE_LABELS:
                amenities.append(FEATURE_LABELS[code])
        amenities = list(set(amenities))  # Remove duplicates
        
        # Build property name
        prop_name = b24_prop.get("name", "Propriété Sans Nom")
        
        # Create slug
        import re
        slug = re.sub(r'[^a-z0-9]+', '-', prop_name.lower()).strip('-')
        
        # Get description from templates (usually template1 or template2)
        prop_templates = b24_prop.get("templates", {})
        all_templates = strip_private_templates({**prop_templates, **room_templates})
        
        # Try to find description in templates
        desc = ""
        for tpl_key in ["template1", "template2", "template4", "template5"]:
            tpl_val = all_templates.get(tpl_key, "")
            if tpl_val and len(tpl_val) > len(desc) and not tpl_val.startswith("http"):
                desc = tpl_val
        
        # Get check-in/out times
        check_in_start = b24_prop.get("checkInStart", "15:00")
        check_in_end = b24_prop.get("checkInEnd", "20:00")
        check_out_end = b24_prop.get("checkOutEnd", "10:00")
        
        # Payment settings
        payment_gateways = b24_prop.get("paymentGateways", {})
        payment_collection = b24_prop.get("paymentCollection", {})
        booking_rules = b24_prop.get("bookingRules", {})
        
        # Generate Beds24 booking URL
        booking_url = f"https://beds24.com/booking2.php?propid={beds24_id}"
        
        property_data = {
            "beds24_id": beds24_id,
            "beds24_room_id": room_id,
            "name": prop_name,
            "slug": slug,
            "description": {
                "fr": desc,
                "en": desc,
                "es": desc,
                "it": desc
            },
            "short_description": {
                "fr": desc[:200] if desc else "",
                "en": desc[:200] if desc else "",
                "es": desc[:200] if desc else "",
                "it": desc[:200] if desc else ""
            },
            "location": f"{b24_prop.get('address', '')}".strip(),
            "city": b24_prop.get("city", "") or "Corse du Sud",
            "category": "vue_mer",  # Default - can be changed manually
            "images": [],  # Beds24 images need separate handling
            "max_guests": max_guests,
            "bedrooms": bedrooms,
            "bathrooms": bathrooms,
            "amenities": amenities,
            "feature_codes": feature_codes_raw,
            "price_from": price_from,
            "currency": b24_prop.get("currency", "EUR"),
            "is_showcase": False,
            "min_stay": min_stay,
            "max_stay": max_stay,
            "security_deposit": security_deposit,
            "cleaning_fee": cleaning_fee,
            "check_in_start": check_in_start,
            "check_in_end": check_in_end,
            "check_out_end": check_out_end,
            "booking_url": booking_url,
            "payment_settings": {
                "gateways": payment_gateways,
                "collection": payment_collection,
                "rules": booking_rules
            },
            "templates": all_templates,
            "coordinates": {
                "lat": float(b24_prop.get("latitude")) if b24_prop.get("latitude") else None,
                "lng": float(b24_prop.get("longitude")) if b24_prop.get("longitude") else None
            },
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        
        if not existing:
            # Create new property - HIDDEN by default (is_active: False)
            property_data["id"] = f"beds24-{beds24_id}"
            property_data["created_at"] = datetime.now(timezone.utc).isoformat()
            property_data["is_active"] = False  # Hidden by default - admin must activate
            await db.properties.insert_one(property_data)
            synced += 1
        else:
            # Update existing property - preserve certain fields
            preserved_fields = ["id", "category", "is_active", "is_showcase", "created_at", "images"]
            for field in preserved_fields:
                if field in existing:
                    property_data[field] = existing[field]
            
            await db.properties.update_one(
                {"beds24_id": beds24_id},
                {"$set": property_data}
            )
            updated += 1
        
        properties_list.append({
            "beds24_id": beds24_id,
            "name": prop_name,
            "city": property_data["city"],
            "amenities_count": len(amenities),
            "room_id": room_id
        })
    
    return {
        "success": True, 
        "synced": synced, 
        "updated": updated,
        "total_beds24": len(beds24_properties),
        "properties": properties_list
    }

@api_router.post("/sync/beds24/activate-all", dependencies=[Depends(require_admin)])
async def activate_all_beds24_properties():
    """Activate all Beds24 synchronized properties"""
    result = await db.properties.update_many(
        {"beds24_id": {"$exists": True}},
        {"$set": {"is_active": True}}
    )
    return {
        "success": True,
        "activated": result.modified_count,
        "message": f"{result.modified_count} propriétés activées"
    }

# ============== EMAIL FUNCTIONS ==============

async def send_booking_confirmation(email: str, name: str, property_name: str, check_in: str, check_out: str):
    """Send booking confirmation email"""
    if not RESEND_API_KEY:
        logger.warning("Resend API key not configured, skipping email")
        return
    
    try:
        resend.Emails.send({
            "from": "Cosy Casa <noreply@cosycasa.fr>",
            "to": [email],
            "subject": f"Confirmation de réservation - {property_name}",
            "html": f"""
            <div style="font-family: 'Manrope', sans-serif; max-width: 600px; margin: 0 auto;">
                <h1 style="color: #2e2e2e;">Merci pour votre réservation</h1>
                <p>Bonjour {name},</p>
                <p>Votre réservation pour <strong>{property_name}</strong> a été confirmée.</p>
                <p><strong>Dates:</strong> {check_in} au {check_out}</p>
                <p>Notre équipe vous contactera prochainement avec plus de détails.</p>
                <p>À bientôt en Corse!</p>
                <p>L'équipe Cosy Casa</p>
            </div>
            """
        })
        logger.info(f"Booking confirmation sent to {email}")
    except Exception as e:
        logger.error(f"Failed to send booking confirmation: {e}")

async def send_contact_notification(name: str, email: str, subject: str, message: str, phone: str = None):
    """Send contact notification to admin via Brevo"""
    if not BREVO_API_KEY:
        logger.warning("Brevo API key not configured, skipping email")
        return
    
    try:
        # Configure Brevo API
        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key['api-key'] = BREVO_API_KEY
        api_instance = sib_api_v3_sdk.TransactionalEmailsApi(sib_api_v3_sdk.ApiClient(configuration))
        
        # Build the email
        send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
            to=[{"email": CONTACT_EMAIL, "name": "Cosy Casa"}],
            sender={"email": BREVO_SENDER_EMAIL, "name": BREVO_SENDER_NAME},
            reply_to={"email": email, "name": name},
            subject=f"[Cosy Casa] Nouveau message: {subject}",
            html_content=f"""
            <div style="font-family: 'Manrope', sans-serif; max-width: 600px; margin: 0 auto;">
                <h1 style="color: #2e2e2e;">Nouveau message de contact</h1>
                <p><strong>Nom:</strong> {name}</p>
                <p><strong>Email:</strong> {email}</p>
                <p><strong>Téléphone:</strong> {phone or 'Non renseigné'}</p>
                <p><strong>Sujet:</strong> {subject}</p>
                <hr>
                <p><strong>Message:</strong></p>
                <p>{message}</p>
            </div>
            """
        )
        
        # Send the email
        api_instance.send_transac_email(send_smtp_email)
        logger.info(f"Contact notification sent via Brevo for {email}")
    except ApiException as e:
        logger.error(f"Brevo API error: {e}")
    except Exception as e:
        logger.error(f"Failed to send contact notification: {e}")

# ============== AUTO SYNC BEDS24 ==============

async def auto_sync_beds24():
    """Background task to sync properties from Beds24 automatically"""
    logger.info("🔄 Starting automatic Beds24 synchronization...")
    
    try:
        beds24_properties = await beds24_service.get_properties()
        
        if not beds24_properties:
            logger.warning("No properties returned from Beds24 API")
            await db.sync_status.update_one(
                {"id": "beds24_sync"},
                {
                    "$set": {
                        "last_sync": datetime.now(timezone.utc).isoformat(),
                        "status": "warning",
                        "message": "No properties returned from API",
                        "synced": 0,
                        "updated": 0
                    }
                },
                upsert=True
            )
            return
        
        synced = 0
        updated = 0
        
        # Feature code to human readable mapping
        FEATURE_LABELS = {
            'WIFI': 'WiFi', 'AIR_CONDITIONING': 'Climatisation', 'HEATING': 'Chauffage',
            'KITCHEN': 'Cuisine équipée', 'DISHWASHER': 'Lave-vaisselle', 'WASHER': 'Lave-linge',
            'DRYER': 'Sèche-linge', 'REFRIGERATOR': 'Réfrigérateur', 'FREEZER': 'Congélateur',
            'MICROWAVE': 'Micro-ondes', 'OVEN': 'Four', 'COFFEE_MAKER': 'Machine à café',
            'KETTLE': 'Bouilloire', 'TOASTER': 'Grille-pain', 'TV': 'Télévision',
            'POOL': 'Piscine', 'POOL_HEATED': 'Piscine chauffée', 'GARDEN': 'Jardin',
            'PARKING': 'Parking', 'PARKING_INCLUDED': 'Parking inclus', 'PARKING_POSSIBLE': 'Parking possible',
            'BALCONY': 'Balcon', 'DECK_PATIO_UNCOVERED': 'Terrasse', 'OUTDOOR_FURNITURE': 'Mobilier extérieur',
            'BEACH_FRONT': 'Front de mer', 'LINENS': 'Linge de maison', 'TOWELS': 'Serviettes',
            'HAIR_DRYER': 'Sèche-cheveux', 'IRON_BOARD': 'Fer à repasser', 'HANGERS': 'Cintres',
            'CLOSET': 'Penderie', 'SMOKE_DETECTOR': 'Détecteur de fumée', 'GAMES': 'Jeux',
            'HIGHCHAIR': 'Chaise haute', 'BED_CRIB': 'Lit bébé', 'PACK_N_PLAY_TRAVEL_CRIB': 'Lit parapluie',
            'PRIVATE_ENTRANCE': 'Entrée privée', 'FAN_PORTABLE': 'Ventilateur', 'WATER_HOT': 'Eau chaude',
            'PETS_NOT_ALLOWED': 'Animaux non admis', 'SMOKING_NOT_ALLOWED': 'Non-fumeur',
            'CLEANING_BEFORE_CHECKOUT': 'Ménage inclus', 'LONG_TERM_RENTERS': 'Location longue durée',
            'BATHROOM_FULL': 'Salle de bain complète', 'GLASSES_WINE': 'Verres à vin',
            'DISHES_UTENSILS': 'Vaisselle et ustensiles', 'BAKING_SHEET': 'Plaque de cuisson',
            'EXTRA_PILLOWS_BLANKETS': 'Oreillers supplémentaires', 'LUGGAGE_DROPOFF': 'Dépôt de bagages',
            'CLOTHES_DRYINGRACK': 'Étendoir à linge', 'VIEW_SEA': 'Vue mer', 'BEACH_ACCESS': 'Accès plage'
        }
        
        for b24_prop in beds24_properties:
            beds24_id = str(b24_prop.get("id"))
            existing = await db.properties.find_one(
                {"beds24_id": beds24_id},
                {"_id": 0}
            )
            
            # Extract room info
            rooms = b24_prop.get("roomTypes", [])
            max_guests = 4
            bedrooms = 1
            bathrooms = 1
            min_stay = None
            max_stay = None
            security_deposit = None
            cleaning_fee = None
            price_from = None
            room_id = None
            feature_codes_raw = []
            room_templates = {}
            
            # Get data from first room type (main listing)
            if rooms:
                room = rooms[0]
                room_id = str(room.get("id"))
                max_guests = room.get("maxPeople", 4) or 4
                min_stay = room.get("minStay")
                max_stay = room.get("maxStay")
                security_deposit = room.get("securityDeposit")
                cleaning_fee = room.get("cleaningFee")
                price_from = room.get("minPrice") or room.get("rackRate")
                
                # Get feature codes (amenities)
                raw_features = room.get("featureCodes", [])
                for feat in raw_features:
                    if isinstance(feat, list):
                        feature_codes_raw.extend(feat)
                    else:
                        feature_codes_raw.append(feat)
                
                room_templates = room.get("templates", {})
                
                # Count bedrooms
                bedroom_count = sum(1 for f in raw_features if isinstance(f, list) and 'BEDROOM' in f)
                if bedroom_count > 0:
                    bedrooms = bedroom_count

                # Count bathrooms (BATHROOM_FULL, BATHROOM_HALF, etc.)
                bathroom_count = sum(
                    1 for f in raw_features
                    if isinstance(f, list) and any(isinstance(c, str) and 'BATHROOM' in c for c in f)
                )
                if bathroom_count > 0:
                    bathrooms = bathroom_count

            # Convert feature codes to readable amenities
            amenities = []
            for code in feature_codes_raw:
                if code in FEATURE_LABELS:
                    amenities.append(FEATURE_LABELS[code])
            amenities = list(set(amenities))
            
            prop_name = b24_prop.get("name", "Propriété Sans Nom")
            
            import re
            slug = re.sub(r'[^a-z0-9]+', '-', prop_name.lower()).strip('-')
            
            # Get description from templates
            prop_templates = b24_prop.get("templates", {})
            all_templates = strip_private_templates({**prop_templates, **room_templates})
            
            desc = ""
            for tpl_key in ["template1", "template2", "template4", "template5"]:
                tpl_val = all_templates.get(tpl_key, "")
                if tpl_val and len(tpl_val) > len(desc) and not tpl_val.startswith("http"):
                    desc = tpl_val
            
            # Get check-in/out times
            check_in_start = b24_prop.get("checkInStart", "15:00")
            check_in_end = b24_prop.get("checkInEnd", "20:00")
            check_out_end = b24_prop.get("checkOutEnd", "10:00")
            
            # Payment settings
            payment_gateways = b24_prop.get("paymentGateways", {})
            payment_collection = b24_prop.get("paymentCollection", {})
            booking_rules = b24_prop.get("bookingRules", {})
            
            booking_url = f"https://beds24.com/booking2.php?propid={beds24_id}"
            
            property_data = {
                "beds24_id": beds24_id,
                "beds24_room_id": room_id,
                "name": prop_name,
                "slug": slug,
                "description": {"fr": desc, "en": desc, "es": desc, "it": desc},
                "short_description": {"fr": desc[:200] if desc else "", "en": desc[:200] if desc else "", "es": desc[:200] if desc else "", "it": desc[:200] if desc else ""},
                "location": f"{b24_prop.get('address', '')}".strip(),
                "city": b24_prop.get("city", "") or "Corse du Sud",
                "max_guests": max_guests,
                "bedrooms": bedrooms,
                "bathrooms": bathrooms,
                "amenities": amenities,
                "feature_codes": feature_codes_raw,
                "price_from": price_from,
                "currency": b24_prop.get("currency", "EUR"),
                "min_stay": min_stay,
                "max_stay": max_stay,
                "security_deposit": security_deposit,
                "cleaning_fee": cleaning_fee,
                "check_in_start": check_in_start,
                "check_in_end": check_in_end,
                "check_out_end": check_out_end,
                "booking_url": booking_url,
                "payment_settings": {
                    "gateways": payment_gateways,
                    "collection": payment_collection,
                    "rules": booking_rules
                },
                "templates": all_templates,
                "coordinates": {
                    "lat": float(b24_prop.get("latitude")) if b24_prop.get("latitude") else None,
                    "lng": float(b24_prop.get("longitude")) if b24_prop.get("longitude") else None
                },
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            
            if not existing:
                property_data["id"] = f"beds24-{beds24_id}"
                property_data["created_at"] = datetime.now(timezone.utc).isoformat()
                property_data["is_active"] = False  # Hidden by default
                property_data["is_showcase"] = False
                property_data["category"] = "vue_mer"
                property_data["images"] = []
                await db.properties.insert_one(property_data)
                synced += 1
                logger.info(f"  ➕ New property: {prop_name} (hidden)")
            else:
                # Always preserve admin-managed fields
                property_data["id"] = existing.get("id", f"beds24-{beds24_id}")
                property_data["is_active"] = existing.get("is_active", False)
                property_data["is_showcase"] = existing.get("is_showcase", False)
                property_data["fluxia_mandate"] = existing.get("fluxia_mandate", True)
                property_data["category"] = existing.get("category", "bedrooms_1_2")
                property_data["images"] = existing.get("images", [])
                property_data["created_at"] = existing.get("created_at", datetime.now(timezone.utc).isoformat())
                property_data["custom_fields"] = existing.get("custom_fields", False)

                # If admin has manually edited this property, preserve all editorial fields
                if existing.get("custom_fields"):
                    for field in ["name", "description", "city"]:
                        if field in existing:
                            property_data[field] = existing[field]

                await db.properties.update_one({"beds24_id": beds24_id}, {"$set": property_data})
                updated += 1
        
        await db.sync_status.update_one(
            {"id": "beds24_sync"},
            {
                "$set": {
                    "last_sync": datetime.now(timezone.utc).isoformat(),
                    "status": "success",
                    "message": f"Synced {synced} new, updated {updated} existing",
                    "synced": synced,
                    "updated": updated,
                    "total_beds24": len(beds24_properties)
                }
            },
            upsert=True
        )
        
        logger.info(f"✅ Auto-sync complete: {synced} new, {updated} updated")
        
    except Exception as e:
        logger.error(f"❌ Auto-sync failed: {e}")
        await db.sync_status.update_one(
            {"id": "beds24_sync"},
            {"$set": {"last_sync": datetime.now(timezone.utc).isoformat(), "status": "error", "message": str(e)}},
            upsert=True
        )

@api_router.get("/sync/status", dependencies=[Depends(require_admin)])
async def get_sync_status():
    """Get the status of the last Beds24 sync"""
    status = await db.sync_status.find_one({"id": "beds24_sync"}, {"_id": 0})
    
    next_run = None
    if scheduler.running:
        jobs = scheduler.get_jobs()
        if jobs:
            next_run = jobs[0].next_run_time.isoformat() if jobs[0].next_run_time else None
    
    return {
        "sync_enabled": BEDS24_SYNC_ENABLED,
        "sync_interval_hours": BEDS24_SYNC_INTERVAL_HOURS,
        "scheduler_running": scheduler.running,
        "next_sync": next_run,
        "last_sync": status
    }

@api_router.post("/sync/trigger", dependencies=[Depends(require_admin)])
async def trigger_sync():
    """Manually trigger a Beds24 sync"""
    await auto_sync_beds24()
    status = await db.sync_status.find_one({"id": "beds24_sync"}, {"_id": 0})
    return {"success": True, "status": status}

# Include the router in the main app
app.include_router(api_router)

# CORS configuration
cors_origins_env = os.environ.get('CORS_ORIGINS', '*')
if cors_origins_env == '*':
    cors_origins = ["*"]
    allow_credentials = False
else:
    cors_origins = [origin.strip() for origin in cors_origins_env.split(',')]
    allow_credentials = True

app.add_middleware(
    CORSMiddleware,
    allow_credentials=allow_credentials,
    allow_origins=cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Initialize database indexes and start scheduler"""
    # Create indexes
    await db.properties.create_index("id", unique=True)
    await db.properties.create_index("beds24_id")
    await db.properties.create_index("category")
    await db.properties.create_index("city")
    await db.bookings.create_index("id", unique=True)
    await db.contact_requests.create_index("id", unique=True)
    await db.sync_status.create_index("id", unique=True)
    await db.booking_consents.create_index("id", unique=True)
    await db.booking_consents.create_index([("property_id", 1), ("check_in", 1)])
    logger.info("Database indexes created")
    
    # Start scheduler for auto-sync
    if BEDS24_SYNC_ENABLED and BEDS24_TOKEN:
        scheduler.add_job(
            auto_sync_beds24,
            IntervalTrigger(hours=BEDS24_SYNC_INTERVAL_HOURS),
            id='beds24_auto_sync',
            name='Beds24 Auto Sync',
            replace_existing=True
        )
        scheduler.start()
        logger.info(f"🚀 Beds24 auto-sync scheduler started (every {BEDS24_SYNC_INTERVAL_HOURS} hour(s))")
        
        # Run initial sync after 30 seconds to let the server start
        import asyncio
        asyncio.create_task(delayed_initial_sync())
    else:
        logger.info("⏸️ Beds24 auto-sync is disabled or no token configured")

async def delayed_initial_sync():
    """Run initial sync after a short delay"""
    await asyncio.sleep(30)
    logger.info("Running initial Beds24 sync...")
    await auto_sync_beds24()

@app.on_event("shutdown")
async def shutdown_db_client():
    """Shutdown scheduler and close database connection"""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler stopped")
    client.close()
