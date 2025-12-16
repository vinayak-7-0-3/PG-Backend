from datetime import datetime
from app.database.connections import mongo, COLLECTIONS
from app.database.models import Rent

async def generate_monthly_rents():
    now = datetime.utcnow()
    current_month_str = now.strftime("%Y-%m")
    
    active_tenants_cursor = mongo.db[COLLECTIONS['tenants']].find({
        "is_active": True,
        "room_number": {"$ne": None} # Must have a room
    })
    
    active_tenants = await active_tenants_cursor.to_list(length=1000)
    
    created_count = 0
    
    for tenant in active_tenants:
        tenant_id = tenant["_id"]
        room_id = tenant["room_number"]

        # 3. Check if rent already exists for this tenant + this month
        # (Prevents duplicate bills if the script runs twice)
        existing_rent = await mongo.db[COLLECTIONS['rents']].find_one({
            "tenant_id": tenant_id,
            "billing_month": current_month_str
        })

        if existing_rent:
            continue

        # 4. Fetch Room details to get the price
        room = await mongo.db[COLLECTIONS['rooms']].find_one({"room_number": room_id})
        if not room:
            print(f"Error: Room not found for tenant {tenant['email']}")
            continue

        # 5. Create the Rent Record
        new_rent = Rent(
            tenant_id=str(tenant_id),
            tenant_name=tenant["email"],
            room_number=int(room_id),
            billing_month=current_month_str,
            total_amount=room['price_per_month'],
            due_date=datetime(now.year, now.month, 5), # Due on the 5th
            status="pending", # Default status
            created_at=now
        )

        # Insert into DB
        await mongo.db[COLLECTIONS['rents']].insert_one(
            new_rent.model_dump(by_alias=True, exclude=["id"])
        )
        created_count += 1