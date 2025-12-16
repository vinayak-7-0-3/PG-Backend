from fastapi import APIRouter

router = APIRouter()

@router.post("/login")
async def create_plan(user):
    return {"msg": "Hello World"}