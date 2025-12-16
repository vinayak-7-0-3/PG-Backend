from fastapi import APIRouter, Depends, HTTPException, status
from datetime import timedelta

from app import Config
from app.database.connections import mongo, COLLECTIONS
from app.core.login import verify_password, create_access_token
from .models.login import Token, LoginRequest

login_router = APIRouter()

@login_router.post("/loginadmin", response_model=Token)
async def login_admin(form_data: LoginRequest):

    if (form_data.username == Config.ADMIN_EMAIL and 
        form_data.password == Config.ADMIN_PASS):
        
        access_token = create_access_token(
            data={"sub": "superadmin"}, # distinct ID for the super user
            expires_delta=timedelta(minutes=60)
        )
        return {"access_token": access_token, "token_type": "bearer"}

    admin_record = await mongo.db[COLLECTIONS['admins']].find_one(
        {"username": form_data.username}
    )

    if not admin_record or not verify_password(form_data.password, admin_record['password_hash']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": admin_record['username']},
        expires_delta=timedelta(minutes=30)
    )
    return {"access_token": access_token, "token_type": "bearer"}


from .models.login import UserLoginRequest, Token # Import the new model

@login_router.post("/login", response_model=Token)
async def login_user(form_data: UserLoginRequest):

    user_record = await mongo.db[COLLECTIONS['users']].find_one(
        {"email": form_data.email}
    )

    if not user_record or not verify_password(form_data.password, user_record['password_hash']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": user_record['email']}, 
        expires_delta=timedelta(minutes=30)
    )

    return {"access_token": access_token, "token_type": "bearer"}