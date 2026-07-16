import bcrypt
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.user_service import UserService
from services.auth_service import AuthService
from typing import Optional
from pymongo.errors import DuplicateKeyError


#dependency injection for the user service. 
user_service = UserService()
auth_service = AuthService(user_service)
#Creates user 
class UserCreate(BaseModel):
    username: str
    password: str
    first_name: str
    last_name: str
    email: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None

#Payload for userRepository
class UserResponse(BaseModel):
    id: int
    username: str
    first_name: str
    last_name: str
    email: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  
    user: UserResponse
#Login credentials come in as a JSON body (keeps the password out of the URL)
class LoginRequest(BaseModel):
    username: str
    password: str

#initializes the controller with the router and the user model
router = APIRouter()


#My API endpoints for the user controller.
@router.get("/users", response_model=list[UserResponse])
def get_users():
    return user_service.get_all_users() 

@router.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
    try:
        return user_service.create_user(user.model_dump())
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Username already exists")

@router.post("/users/login", response_model=TokenResponse)
def login_user(credentials: LoginRequest):
    user = auth_service.authenticate_user(credentials.username, credentials.password)
    # Fail closed if: no such user, the user has no stored password (e.g. seed
    # data), or the password doesn't match. Same generic 401 for every case so
    # we don't leak which usernames exist.
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    # Generate a JWT token for the authenticated user
    access_token = auth_service.create_access_token({"sub": str(user["id"])})
    return TokenResponse(access_token=access_token, user=UserResponse(**user))  # Unpack user dict into UserResponse model

@router.patch("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, updated_fields: UserUpdate):
    #exclude_unset=True ensures that only provided fields are updated
    try:
        updated_user = user_service.update_user(user_id, updated_fields.model_dump(exclude_unset=True))
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Username already exists")
    if updated_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user

@router.delete("/users/{user_id}")
def delete_user(user_id: int):
    success = user_service.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}