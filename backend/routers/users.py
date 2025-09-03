# routers/users.py
from fastapi import APIRouter, HTTPException, Depends
from supabase_client import supabase
from models import UserCreate, ActivityLogCreate
from dependencies import get_current_admin_user
from pydantic import BaseModel, EmailStr
import hashlib

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    # dependencies=[Depends(get_current_admin_user)]  # Tạm thời bỏ qua
)

# Model cho login
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/auth/login")
def login_user(login: LoginRequest):
    """
    Đăng nhập user bằng cách kiểm tra bảng users
    """
    try:
        print(f"Login attempt for: {login.email}")

        # Tìm user trong bảng users
        result = supabase.table('users').select('*').eq('email', login.email).execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(status_code=401, detail="Email không tồn tại")

        user = result.data[0]

        # Hash password và so sánh
        hashed_input = hashlib.sha256(login.password.encode()).hexdigest()

        if hashed_input != user['hashed_password']:
            raise HTTPException(status_code=401, detail="Mật khẩu không đúng")

        # Lấy thông tin role
        role_result = supabase.table('roles').select('name').eq('id', user['role_id']).execute()
        role_name = role_result.data[0]['name'] if role_result.data else 'user'

        print(f"Login successful for {login.email} with role {role_name}")

        # Log activity khi đăng nhập với online_status = true
        try:
            # Sử dụng raw SQL để tránh vấn đề schema cache
            activity_data = {
                "user_id": user['id'],
                "chatflow_id": 0,  # 0 for login activity
                "action_type": "login",
                "online_status": True
            }

            # Thử insert bằng RPC trước
            try:
                supabase.rpc('exec_sql', {
                    'sql': f'''
                    INSERT INTO activity_logs (user_id, chatflow_id, action_type, online_status)
                    VALUES ({activity_data['user_id']}, {activity_data['chatflow_id']}, '{activity_data['action_type']}', {activity_data['online_status']})
                    '''
                })
            except:
                # Fallback: sử dụng table API với chỉ các trường cũ
                supabase.table('activity_logs').insert({
                    "user_id": user['id'],
                    "chatflow_id": 0
                }).execute()

            print(f"Login activity logged for user {user['id']}")
        except Exception as e:
            print(f"Failed to log login activity: {e}")

        return {
            "message": "Đăng nhập thành công",
            "user": {
                "id": user['id'],
                "username": user['username'],
                "email": user['email'],
                "full_name": user['full_name'],
                "role_id": user['role_id'],
                "department_id": user.get('department_id')
            },
            "role": role_name
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@router.post("/auth/logout")
def logout_user(user_id: int):
    """
    Đăng xuất user và cập nhật trạng thái online
    """
    try:
        print(f"Logout for user_id: {user_id}")

        # Log activity khi đăng xuất với online_status = false
        try:
            sql = f'''
            INSERT INTO activity_logs (user_id, chatflow_id, action_type, online_status)
            VALUES ({user_id}, 0, 'logout', false)
            '''
            supabase.rpc('exec_sql', {'sql': sql})
        except:
            # Fallback: sử dụng table API với chỉ các trường cũ
            supabase.table('activity_logs').insert({
                "user_id": user_id,
                "chatflow_id": 0
            }).execute()
        print(f"Logout activity logged for user {user_id}")

        return {"message": "Đăng xuất thành công"}

    except Exception as e:
        print(f"Logout error: {str(e)}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@router.post("/", status_code=201)
def create_new_user(user: UserCreate):
    """
    Tạo một tài khoản nhân viên mới.
    - Admin (role_id=1): Lưu cả Supabase Auth và database
    - User/Manager (role_id=2,3): Chỉ lưu database, không tạo Auth account
    """
    try:
        print(f"Creating user with data: {user.dict()}")  # Debug log

        supabase_user_id = None

        # Chỉ tạo Auth account nếu là Admin (role_id = 1)
        if user.role_id == 1:
            print("Creating Admin user in Supabase Auth...")
            new_user = supabase.auth.admin.create_user({
                "email": user.email,
                "password": user.password,
                "email_confirm": True, # Tự động xác thực email
                "user_metadata": {
                    "full_name": user.full_name,
                    "username": user.username,
                    "role_id": user.role_id
                }
            })
            supabase_user_id = new_user.user.id
            print(f"Admin Auth user created: {supabase_user_id}")
        else:
            print(f"Creating {user.role_id == 2 and 'User' or 'Manager'} in database only (no Auth)")

        # Thêm vào bảng users
        user_data = {
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role_id": user.role_id,
            "is_active": True
        }

        # Hash password cho tất cả users (bao gồm cả User/Manager)
        hashed_password = hashlib.sha256(user.password.encode()).hexdigest()
        user_data["hashed_password"] = hashed_password
        print(f"Password hashed for {user.username}: {hashed_password[:10]}...")  # Debug log (chỉ hiển thị 10 ký tự đầu)

        user_result = supabase.table('users').insert(user_data).execute()
        print(f"User created in database: {user_result.data}")

        return {
            "message": f"{'Admin' if user.role_id == 1 else 'User/Manager'} created successfully",
            "user": supabase_user_id,
            "database_user": user_result.data,
            "auth_created": user.role_id == 1
        }
    except Exception as e:
        print(f"Error creating user: {str(e)}")  # Debug log
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/")
def list_all_users(department_id: int = None):
    """
    Lấy danh sách tất cả nhân viên từ bảng users, có thể filter theo department
    """
    try:
        query = supabase.table('users').select('''
            *,
            departments!users_department_id_fkey(name, description)
        ''').order('id')

        if department_id:
            query = query.eq('department_id', department_id)

        result = query.execute()
        return {"users": result.data}
    except Exception as e:
        print(f"Error fetching users: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{user_id}")
def update_user(user_id: int, user_data: dict):
    """
    Cập nhật thông tin nhân viên trong database.
    """
    try:
        # Cập nhật thông tin user trong bảng users
        update_data = {}
        if 'username' in user_data:
            update_data['username'] = user_data['username']
        if 'email' in user_data:
            update_data['email'] = user_data['email']
        if 'full_name' in user_data:
            update_data['full_name'] = user_data['full_name']
        if 'department_id' in user_data:
            update_data['department_id'] = user_data['department_id']
        if 'is_active' in user_data:
            update_data['is_active'] = user_data['is_active']
        if 'role_id' in user_data:
            update_data['role_id'] = user_data['role_id']

        if update_data:
            result = supabase.table('users').update(update_data).eq('id', user_id).execute()
            return {"message": "User updated successfully", "user": result.data}
        else:
            raise HTTPException(status_code=400, detail="No valid fields to update")
    except Exception as e:
        print(f"Error updating user: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int):
    """
    Xóa tài khoản nhân viên khỏi database.
    """
    try:
        # Xóa user khỏi bảng users
        result = supabase.table('users').delete().eq('id', user_id).execute()
        return {"message": "User deleted successfully"}
    except Exception as e:
        print(f"Error deleting user: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/activity/log")
def log_user_activity(activity: ActivityLogCreate):
    """
    Ghi log hoạt động của user khi truy cập chatflow.
    """
    try:
        print(f"Logging activity: user_id={activity.user_id}, chatflow_id={activity.chatflow_id}, action={activity.action_type}")

        # Sử dụng raw SQL để tránh vấn đề schema cache
        try:
            sql = f'''
            INSERT INTO activity_logs (user_id, chatflow_id, action_type, online_status)
            VALUES ({activity.user_id}, {activity.chatflow_id}, '{activity.action_type}', {activity.online_status if activity.online_status is not None else 'NULL'})
            '''
            supabase.rpc('exec_sql', {'sql': sql})
        except:
            # Fallback: sử dụng table API với chỉ các trường cũ
            supabase.table('activity_logs').insert({
                "user_id": activity.user_id,
                "chatflow_id": activity.chatflow_id
            }).execute()

        print(f"Activity logged: {activity.dict()}")

        return {"message": "Activity logged successfully", "activity": activity.dict()}
    except Exception as e:
        print(f"Error logging activity: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/activity/logs")
def get_activity_logs(current_user = Depends(get_current_admin_user)):
    """
    Lấy danh sách activity logs với thông tin user và chatflow.
    Chỉ admin mới có thể truy cập.
    """
    try:
        # Join với bảng users và chatflows để lấy thông tin chi tiết
        result = supabase.table('activity_logs').select('''
            *,
            users!fk_user(username, full_name, email),
            chatflows!fk_chatflow(name)
        ''').order('access_time', desc=True).execute()

        return {"activity_logs": result.data}
    except Exception as e:
        print(f"Error fetching activity logs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/activity/logs/test")
def get_activity_logs_test():
    """
    Lấy danh sách activity logs với thông tin user và chatflow (không cần authentication).
    """
    try:
        # Join với bảng users và chatflows để lấy thông tin chi tiết
        result = supabase.table('activity_logs').select('''
            *,
            users!fk_user(username, full_name, email),
            chatflows!fk_chatflow(name)
        ''').order('access_time', desc=True).execute()

        return {"activity_logs": result.data}
    except Exception as e:
        print(f"Error fetching activity logs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))