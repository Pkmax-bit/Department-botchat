# models.py
from pydantic import BaseModel, EmailStr
from typing import Optional

# Model cho việc tạo người dùng mới
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: str
    role_id: int = 2

# Model cho bảng users (database)
class UserResponse(BaseModel):
    id: int
    username: str
    full_name: str
    email: str
    role_id: int
    department_id: Optional[int]
    is_active: bool
    created_at: Optional[str]
    updated_at: Optional[str]

# Model cho Activity Log
class ActivityLogCreate(BaseModel):
    user_id: int
    chatflow_id: int = 0  # 0 for login/logout activities
    action_type: str = "access"  # "login", "logout", "access"
    online_status: Optional[bool] = None  # True for login, False for logout, None for access

class ActivityLogResponse(BaseModel):
    id: int
    user_id: int
    chatflow_id: int
    action_type: str
    online_status: Optional[bool]
    access_time: Optional[str]

# Model cho Chatflow
class ChatflowCreate(BaseModel):
    name: str
    embed_url: str
    department_id: Optional[int] = None
    is_enabled: bool = True

class ChatflowUpdate(BaseModel):
    name: Optional[str] = None
    embed_url: Optional[str] = None
    department_id: Optional[int] = None
    is_enabled: Optional[bool] = None

# Model cho Department
class DepartmentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    manager_id: Optional[int] = None
    is_active: bool = True

class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    manager_id: Optional[int] = None
    is_active: Optional[bool] = None

class DepartmentResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    manager_id: Optional[int]
    is_active: bool
    created_at: Optional[str]
    updated_at: Optional[str]

# Model cho Department Member
class DepartmentMemberCreate(BaseModel):
    department_id: int
    user_id: int
    role_in_department: str = "member"

class DepartmentMemberResponse(BaseModel):
    id: int
    department_id: int
    user_id: int
    role_in_department: str
    joined_at: Optional[str]

# Model cho Feedback
class FeedbackCreate(BaseModel):
    user_id: Optional[int] = None
    subject: str
    message: str
    category: str = "general"  # "general", "bug", "feature", "improvement"
    priority: str = "medium"   # "low", "medium", "high", "urgent"

class FeedbackResponse(BaseModel):
    id: int
    user_id: int
    subject: str
    message: str
    category: str
    priority: str
    status: str
    created_at: Optional[str]
    updated_at: Optional[str]

# Model cho Chat History
class ChatHistoryCreate(BaseModel):
    name_app: str
    user_message: str
    bot_response: str
    user_id: Optional[int] = None
    session_id: Optional[str] = None

class ChatHistoryResponse(BaseModel):
    id: int
    name_app: str
    user_message: str
    bot_response: str
    user_id: Optional[int]
    session_id: Optional[str]
    timestamp: Optional[str]