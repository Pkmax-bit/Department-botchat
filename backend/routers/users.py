# routers/users.py
from fastapi import APIRouter, HTTPException, Depends
from supabase_client import supabase
from models import UserCreate

# TODO: Chúng ta sẽ thêm dependency để kiểm tra quyền admin ở bước sau
# from dependencies import get_current_admin_user 

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    # dependencies=[Depends(get_current_admin_user)] # Bỏ comment sau khi tạo dependency
)

@router.post("/", status_code=201)
def create_new_user(user: UserCreate):
    """
    Tạo một tài khoản nhân viên mới.
    """
    try:
        # Dùng quyền admin để tạo user mà không cần xác thực email
        new_user = supabase.auth.admin.create_user({
            "email": user.email,
            "password": user.password,
            "email_confirm": True, # Tự động xác thực email
            "user_metadata": {"full_name": user.full_name}
        })
        return {"message": "User created successfully", "user": new_user.user.id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/")
def list_all_users():
    """
    Lấy danh sách tất cả nhân viên.
    """
    try:
        users = supabase.auth.admin.list_users()
        return users
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Các API để SỬA và XÓA user cũng sẽ được thêm vào đây tương tự