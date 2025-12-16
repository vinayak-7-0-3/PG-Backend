from datetime import datetime
from typing import Optional, List, Annotated
from pydantic import BaseModel, Field, EmailStr, BeforeValidator

PyObjectId = Annotated[str, BeforeValidator(str)]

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
    room_number: str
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
    room_id: Optional[PyObjectId] = None 
    rent_status: str = "paid"  # 'paid', 'pending', 'overdue'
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