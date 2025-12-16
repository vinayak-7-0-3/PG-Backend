from datetime import datetime
from typing import Optional, List, Annotated
from pydantic import BaseModel, Field, EmailStr, BeforeValidator

PyObjectId = Annotated[str, BeforeValidator(str)]

def fix_id(doc):
    if doc:
        doc["_id"] = str(doc["_id"])
    return doc

class MongoBaseModel(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)

    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}

class Admin(MongoBaseModel):
    username: str
    email: EmailStr
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Room(MongoBaseModel):
    room_number: int
    floor: int
    capacity: int = 2
    price_per_month: float
    features: List[str] = []
    is_occupied: bool = False
    current_tenant_ids: List[PyObjectId] = [] 

class Tenant(MongoBaseModel):
    full_name: str
    email: EmailStr
    password_hash: str
    phone: str
    permanent_address: str
    room_number: Optional[int] = None 
    joined_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

class Complaint(MongoBaseModel):
    tenant_id: PyObjectId
    room_id: Optional[PyObjectId] = None
    title: str
    description: str
    severity: str = "low"  # 'low', 'medium', 'high', 'emergency'
    status: str = "open"   # 'open', 'in_progress', 'resolved'
    created_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None

class Rent(MongoBaseModel):
    tenant_id: PyObjectId
    tenant_name: str
    room_number: int
    
    # Billing Info
    billing_month: str   # Format: "YYYY-MM" (e.g., "2023-12") for easy grouping
    total_amount: float
    due_date: datetime
    
    # Payment Tracking
    status: str = "pending"  # Options: 'pending', 'paid', 'overdue', 'partial'
    amount_paid: float = 0.0 # To track partial payments
    
    # Transaction Details (filled when payment is made)
    paid_at: Optional[datetime] = None
    payment_method: Optional[str] = None # e.g., "UPI", "Cash", "Bank Transfer"
    transaction_id: Optional[str] = None # UPI Ref ID or Bank Transaction ID
    
    created_at: datetime = Field(default_factory=datetime.utcnow)