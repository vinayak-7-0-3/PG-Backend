from fastapi import APIRouter, HTTPException, Header, Depends
from typing import List
from bson import ObjectId
from app.database.models import Tenant, Room, Complaint, Rent, fix_id
from app.database.connections import mongo

user_router = APIRouter()

def fix_id(doc):
    if doc:
        doc["_id"] = str(doc["_id"])
    return doc

# --- Authentication Dependency (Mock) ---
async def get_current_tenant(x_tenant_id: str = Header(...)):
    """
    In production, replace this with JWT token verification.
    This fetches the tenant from DB based on the ID passed in header.
    """
    if not ObjectId.is_valid(x_tenant_id):
        raise HTTPException(status_code=400, detail="Invalid Tenant ID")
        
    tenant = await mongo.db.tenants.find_one({"_id": ObjectId(x_tenant_id)})
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return fix_id(tenant)

# --- Routes ---

@user_router.get("/me")
async def get_my_profile(current_tenant: dict = Depends(get_current_tenant)):
    """Get current logged-in tenant details"""
    return current_tenant

@user_router.get("/my-room")
async def get_my_room(current_tenant: dict = Depends(get_current_tenant)):
    """Get details of the room assigned to the tenant"""
    room_number = current_tenant.get("room_number")
    if not room_number:
        raise HTTPException(status_code=404, detail="No room assigned yet")
        
    room = await mongo.db.rooms.find_one({"room_number": room_number})
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return fix_id(room)

@user_router.get("/my-complaints")
async def get_my_complaints(current_tenant: dict = Depends(get_current_tenant)):
    """Get complaints filed only by this tenant"""
    complaints = await mongo.db.complaints.find(
        {"tenant_id": ObjectId(current_tenant["id"])}
    ).to_list(100)
    return [fix_id(c) for c in complaints]

@user_router.post("/complaints", status_code=201)
async def create_complaint(
    complaint: Complaint, 
    current_tenant: dict = Depends(get_current_tenant)
):
    """Create a complaint linked to the current user"""
    # Force the tenant_id to match the logged-in user (prevent spoofing)
    complaint_data = complaint.model_dump(by_alias=True, exclude=["id"])
    complaint_data["tenant_id"] = ObjectId(current_tenant["id"])
    
    result = await mongo.db.complaints.insert_one(complaint_data)
    created_complaint = await mongo.db.complaints.find_one({"_id": result.inserted_id})
    return fix_id(created_complaint)


@user_router.get("/my-rents")
async def get_my_rents(current_tenant: dict = Depends(get_current_tenant)):
    """Get rent history only for this tenant"""
    rents = await mongo.db.rents.find(
        {"tenant_id": ObjectId(current_tenant["id"])}
    ).sort("billing_month", -1).to_list(100)
    return [fix_id(r) for r in rents]