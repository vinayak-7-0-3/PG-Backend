from fastapi import APIRouter, HTTPException, Body, status
from bson import ObjectId

from app.database.models import *
from app.database.connections import mongo

from app.core.scheduler import generate_monthly_rents

admin_router = APIRouter()

def fix_id(doc):
    if doc:
        doc["_id"] = str(doc["_id"])
    return doc


@admin_router.get("/tenants")
async def get_tenants():
    # Access the 'db' attribute of your 'mongo' instance
    tenants = await mongo.db.tenants.find().to_list(100)
    return [fix_id(t) for t in tenants]

@admin_router.post("/tenants", status_code=status.HTTP_201_CREATED)
async def create_tenant(tenant: Tenant):
    new_tenant = tenant.model_dump(by_alias=True, exclude=["id"])
    result = await mongo.db.tenants.insert_one(new_tenant)
    created_tenant = await mongo.db.tenants.find_one({"_id": result.inserted_id})
    await generate_monthly_rents()
    return fix_id(created_tenant)

@admin_router.get("/rooms")
async def get_rooms():
    rooms = await mongo.db.rooms.find().to_list(100)
    return [fix_id(r) for r in rooms]

@admin_router.post("/rooms", status_code=status.HTTP_201_CREATED)
async def create_room(room: Room):
    new_room = room.model_dump(by_alias=True, exclude=["id"])
    result = await mongo.db.rooms.insert_one(new_room)
    created_room = await mongo.db.rooms.find_one({"_id": result.inserted_id})
    return fix_id(created_room)

@admin_router.get("/complaints")
async def get_complaints():
    complaints = await mongo.db.complaints.find().to_list(100)
    return [fix_id(c) for c in complaints]

@admin_router.post("/complaints", status_code=status.HTTP_201_CREATED)
async def create_complaint(complaint: Complaint):
    new_c = complaint.model_dump(by_alias=True, exclude=["id"])
    result = await mongo.db.complaints.insert_one(new_c)
    return fix_id(await mongo.db.complaints.find_one({"_id": result.inserted_id}))

@admin_router.patch("/complaints/{id}")
async def update_complaint_status(id: str, payload: dict = Body(...)):
    update_data = {}
    if "status" in payload:
        update_data["status"] = payload["status"]
    if "resolved_at" in payload:
        update_data["resolved_at"] = payload["resolved_at"]

    result = await mongo.db.complaints.update_one(
        {"_id": ObjectId(id)},
        {"$set": update_data}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return {"message": "Complaint updated"}

@admin_router.get("/rents")
async def get_rents():
    rents = await mongo.db.rents.find().to_list(100)
    return [fix_id(r) for r in rents]

@admin_router.post("/rents", status_code=status.HTTP_201_CREATED)
async def create_rent(rent: Rent):
    new_rent = rent.model_dump(by_alias=True, exclude=["id"])
    result = await mongo.db.rents.insert_one(new_rent)
    return fix_id(await mongo.db.rents.find_one({"_id": result.inserted_id}))

@admin_router.get("/admin/trigger-rent-generation")
async def manual_rent_generation():
    await generate_monthly_rents()
    return {"message": "Rent generation process triggered successfully."}