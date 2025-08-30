# models.py
from pydantic import BaseModel, EmailStr
from typing import Optional

# Model cho việc tạo người dùng mới
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

# Model cho việc tạo/cập nhật Chatflow
class ChatflowCreate(BaseModel):
    name: str
    embed_url: str
    is_enabled: Optional[bool] = True

class ChatflowUpdate(BaseModel):
    name: Optional[str] = None
    embed_url: Optional[str] = None
    is_enabled: Optional[bool] = None