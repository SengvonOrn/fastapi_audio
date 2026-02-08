from pydantic import BaseModel, EmailStr
from .user_create import UserResponse, ConfigDict
class LoginSchema(BaseModel):
    email: EmailStr
    password: str
class LoginResponse(BaseModel):
    success: bool
    message: str
    token: str
    user: UserResponse
    model_config = ConfigDict(from_attributes=True)