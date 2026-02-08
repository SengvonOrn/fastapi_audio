from fastapi import FastAPI, APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, session
from typing import List
from app.database import get_db  # Your async session
from app.service.user import create_user, get_user_by_email, get_user_by_id, update_user, delete_user
from app.utils import verify_password
from app.models.users import User
from sqlalchemy import select
from  ..pydanticschemas.user_create import UserCreate, UserUpdate, UserResponse, LoginSchema
from  ..pydanticschemas.user_login import LoginResponse
from fastapi import FastAPI, Header
from ..middleware.auth_middleware import auth_middleware
import jwt

# app = FastAPI()
router = APIRouter()

# CRUD Endpoints
# ------------------------------
# http://localhost:8000/api/users
# Get all users
@router.get("/users", response_model=List[UserResponse])
async def get_all_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    users = result.scalars().all()  
    return users




#  http://localhost:8000/api/users
@router.post("/users", response_model=UserResponse)
async def create_user_endpoint(data: UserCreate, db: AsyncSession = Depends(get_db)):
    existing_user = await get_user_by_email(db, data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists from backend")
    user = await create_user(db, data.username, data.email, data.password)
    return user

# ========================================================================================
    # http://localhost:8000/api/login
# {
#     "email": "seng@gmail.com",
#     "password": "1234567890"
# }

@router.post("/login", response_model=LoginResponse)
async def login(data: LoginSchema, db: AsyncSession = Depends(get_db)):
    # Fetch the user by email  
    # user = await get_user_by_email(db, data.email)
     # or =>
    result = await db.execute(
        select(User).where(User.email == data.email)
    )
    user = result.scalar_one_or_none()
   #----------------------------------------------------------------------------------------------

    # if not user:
    #     raise HTTPException(status_code=401, detail="Invalid email or password")
    # user_db = db.query(User).filter(User.email == data.email).first() # SQLAlchemy ORM query  because AsyncSession does NOT support .query().

    # ---------------------------------------------------------------------------------------------
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    # Verify password
    if not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = jwt.encode({"id": user.id}, "password_key")

    return {
    "success": True,
    "message": "Login successful",
    "token": token,
    "user": {
        "id": user.id,
        "username": user.username,
        "email": user.email
    }
}




# -----------------------------------middleware--------------------------------------------
#  get verify userx-token
#  http://localhost:8000/api/
#  Header = x-auth-token = token id
@router.get("/")
async def current_user_data(db: AsyncSession = Depends(get_db), user_dict = Depends(auth_middleware)):
    result = await db.execute(
        select(User).where(User.id == user_dict['uid'])
       
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(404, "User not found!")
    return {
        "id": user.id,
        "email": user.email,
        "name": user.username,
    }


# -------------------------------------------------------------------------------
# Get single user by ID
@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# -------------------------------------------------------------------------------

# Update user
@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user_endpoint(user_id: int, data: UserUpdate, db: AsyncSession = Depends(get_db)):
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    updated_user = await update_user(db, user, data)
    return updated_user

# Delete user
@router.delete("/users/{user_id}")
async def delete_user_endpoint(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    await delete_user(db, user)
    return {"detail": "User deleted successfully"}


#==============================================


# @router.post("/reset")
# async def reset_password_endpoint(
#     data: ResetPasswordSchema,
#     db: AsyncSession = Depends(get_db)
# ):
#     try:
#         # Find the user
#         result = await db.execute(select(User).where(User.email == data.email))
#         user = result.scalar_one_or_none()
#         if not user:
#             raise HTTPException(status_code=404, detail="User not found")
#         # Hash and update the password
#         user.hashed_password = get_password_hash(data.new_password)
#         await db.commit()
        
#         return {
#             "success": True,
#             "message": f"Password reset successfully for {data.email}"
#         }
#     except HTTPException:
#         raise
#     except Exception as e:
#         await db.rollback()
#         raise HTTPException(status_code=500, detail=str(e))