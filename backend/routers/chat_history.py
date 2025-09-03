# routers/chat_history.py
from fastapi import APIRouter, HTTPException, Depends
from supabase_client import supabase
from models import ChatHistoryCreate, ChatHistoryResponse
from dependencies import get_current_admin_user

router = APIRouter(
    prefix="/chat-history",
    tags=["Chat History"],
    # dependencies=[Depends(get_current_admin_user)]  # Tạm thời bỏ qua
)

@router.post("/", status_code=201)
def create_chat_history(chat: ChatHistoryCreate):
    """
    Tạo một bản ghi lịch sử chat mới
    """
    try:
        data, count = supabase.table('chat_history').insert(chat.dict()).execute()
        return data[1][0]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/apps")
def get_unique_app_names():
    """
    Lấy danh sách các name_app duy nhất từ bảng chat_history
    Trả về số lượng conversation duy nhất đã diễn ra với mỗi app
    """
    try:
        # Lấy danh sách name_app và conversation_id duy nhất
        result = supabase.table('chat_history').select('name_app, conversation_id').execute()

        # Kiểm tra cấu trúc dữ liệu trả về

        # Xử lý dữ liệu dựa trên cấu trúc thực tế
        if isinstance(result.data, list) and len(result.data) > 0:
            # Nếu là list trực tiếp
            records = result.data
        elif hasattr(result.data, 'data') and isinstance(result.data.data, list):
            # Nếu có nested data
            records = result.data.data
        else:
            records = []

        # Đếm số lượng conversation duy nhất cho mỗi app
        app_conversation_counts = {}
        for record in records:
            if isinstance(record, dict) and 'name_app' in record and 'conversation_id' in record:
                app_name = record['name_app']
                conversation_id = record['conversation_id']
                
                if app_name not in app_conversation_counts:
                    app_conversation_counts[app_name] = set()
                
                app_conversation_counts[app_name].add(conversation_id)        # Chuyển thành format dễ sử dụng
        apps = []
        for app_name, conversation_ids in app_conversation_counts.items():
            apps.append({
                "name": app_name,
                "chat_count": len(conversation_ids)  # Số lượng conversation duy nhất
            })

        return apps
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/app/{name_app}")
def get_chat_history_by_app(name_app: str):
    """
    Lấy lịch sử chat của một app cụ thể, sắp xếp theo thời gian
    """
    try:
        from urllib.parse import unquote
        import html
        
        decoded_name_app = unquote(name_app)
        
        # Decode HTML entities nếu có
        html_decoded_name_app = html.unescape(decoded_name_app)

        # Thử query với tên app từ database thực tế
        try:
            # Lấy tất cả tên app có sẵn
            all_apps_result = supabase.table('chat_history').select('name_app').execute()
            available_apps = []
            if hasattr(all_apps_result.data, 'data'):
                available_apps = list(set([record['name_app'] for record in all_apps_result.data.data if 'name_app' in record]))
            else:
                available_apps = list(set([record['name_app'] for record in all_apps_result.data if 'name_app' in record]))

            # Tìm app name chính xác nhất
            matched_app = None
            for app in available_apps:
                # So sánh chính xác
                if app == html_decoded_name_app:
                    matched_app = app
                    break
                # So sánh sau khi decode HTML entities
                elif html.unescape(app) == html_decoded_name_app:
                    matched_app = app
                    break
                # Fuzzy matching nếu cần
                elif html_decoded_name_app.lower() in app.lower() or app.lower() in html_decoded_name_app.lower():
                    matched_app = app
                    break

            if matched_app:
                result = supabase.table('chat_history').select('''
                    *,
                    users!fk_user(username, full_name)
                ''').eq('name_app', matched_app).order('created_at', desc=True).execute()
            else:
                result = {"data": []}
        except:
            # Nếu join thất bại, query không join
            result = supabase.table('chat_history').select('*').eq('name_app', html_decoded_name_app).order('created_at', desc=True).execute()

        # Xử lý cấu trúc dữ liệu
        if isinstance(result.data, list) and len(result.data) > 0:
            records = result.data
        elif hasattr(result.data, 'data') and isinstance(result.data.data, list):
            records = result.data.data
        else:
            records = []

        # Nếu không tìm thấy với exact match, thử tìm gần đúng
        if len(records) == 0:
            all_result = supabase.table('chat_history').select('name_app').execute()
            if hasattr(all_result.data, 'data'):
                all_apps = [record['name_app'] for record in all_result.data.data if 'name_app' in record]
            else:
                all_apps = [record['name_app'] for record in all_result.data if 'name_app' in record]

        return records
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
def get_all_chat_history(limit: int = 100):
    """
    Lấy tất cả lịch sử chat, giới hạn số lượng
    """
    try:
        # Thử query với join users trước
        try:
            result = supabase.table('chat_history').select('''
                *,
                users!fk_user(username, full_name)
            ''').order('created_at', desc=True).limit(limit).execute()
        except:
            # Nếu join thất bại, query không join
            result = supabase.table('chat_history').select('*').order('created_at', desc=True).limit(limit).execute()

        # Xử lý cấu trúc dữ liệu
        if isinstance(result.data, list) and len(result.data) > 0:
            records = result.data
        elif hasattr(result.data, 'data') and isinstance(result.data.data, list):
            records = result.data.data
        else:
            records = []

        return records
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{chat_id}", status_code=204)
def delete_chat_history(chat_id: int):
    """
    Xóa một bản ghi lịch sử chat
    """
    try:
        data, count = supabase.table('chat_history').delete().eq('id', chat_id).execute()
        if not data[1]:
            raise HTTPException(status_code=404, detail="Chat history not found")
        return {"ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
