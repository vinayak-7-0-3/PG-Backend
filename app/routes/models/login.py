from pydantic import BaseModel, EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str

class LoginRequest(BaseModel):
    username: str
    password: str
    role: str = "user"

class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str