# routers/user_chat_sessions_direct.py
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

router = APIRouter(
    prefix="/user-chat-sessions-direct",
    tags=["User Chat Sessions Direct"]
)

# Pydantic models
class UserChatSessionCreate(BaseModel):
    user_id: int
    chatflow_id: int
    conversation_id: str = None
    session_data: dict = None

class UserChatSessionUpdate(BaseModel):
    conversation_id: str = None
    session_data: dict = None
    last_accessed: str = None

class UserChatSessionResponse(BaseModel):
    id: int
    user_id: int
    chatflow_id: int
    conversation_id: str = None
    session_data: dict = None
    last_accessed: str
    created_at: str
    updated_at: str

def get_db_connection():
    """Get direct database connection"""
    try:
        conn = psycopg2.connect(
            host=os.environ.get("SUPABASE_DB_HOST"),
            database=os.environ.get("SUPABASE_DB_NAME", "postgres"),
            user=os.environ.get("SUPABASE_DB_USER"),
            password=os.environ.get("SUPABASE_DB_PASSWORD"),
            port=os.environ.get("SUPABASE_DB_PORT", "5432")
        )
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        raise HTTPException(status_code=500, detail="Database connection failed")

@router.post("/", response_model=UserChatSessionResponse)
def create_or_update_session_direct(session: UserChatSessionCreate):
    """
    Tạo mới hoặc cập nhật session chat của user với chatflow (direct DB connection)
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        # Kiểm tra xem session đã tồn tại chưa
        cursor.execute("""
            SELECT * FROM user_chat_sessions
            WHERE user_id = %s AND chatflow_id = %s
        """, (session.user_id, session.chatflow_id))

        existing = cursor.fetchone()

        now = datetime.now()

        if existing:
            # Cập nhật session hiện có
            update_data = {'updated_at': now}

            if session.conversation_id is not None:
                update_data['conversation_id'] = session.conversation_id
            if session.session_data is not None:
                update_data['session_data'] = json.dumps(session.session_data)

            update_data['last_accessed'] = now

            # Build dynamic update query
            set_parts = []
            values = []
            for key, value in update_data.items():
                set_parts.append(f"{key} = %s")
                values.append(value)

            values.extend([session.user_id, session.chatflow_id])

            query = f"""
                UPDATE user_chat_sessions
                SET {', '.join(set_parts)}
                WHERE user_id = %s AND chatflow_id = %s
                RETURNING *
            """

            cursor.execute(query, values)
        else:
            # Tạo session mới
            session_data = {
                'user_id': session.user_id,
                'chatflow_id': session.chatflow_id,
                'last_accessed': now,
                'created_at': now,
                'updated_at': now
            }

            if session.conversation_id is not None:
                session_data['conversation_id'] = session.conversation_id
            if session.session_data is not None:
                session_data['session_data'] = json.dumps(session.session_data)

            columns = ', '.join(session_data.keys())
            placeholders = ', '.join(['%s'] * len(session_data))
            values = list(session_data.values())

            query = f"""
                INSERT INTO user_chat_sessions ({columns})
                VALUES ({placeholders})
                RETURNING *
            """

            cursor.execute(query, values)

        result = cursor.fetchone()
        conn.commit()

        # Convert to response format
        response_data = dict(result)
        if response_data.get('session_data'):
            response_data['session_data'] = json.loads(response_data['session_data'])

        return response_data

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error creating/updating session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            conn.close()

@router.get("/user/{user_id}/chatflow/{chatflow_id}", response_model=UserChatSessionResponse)
def get_user_chatflow_session_direct(user_id: int, chatflow_id: int):
    """
    Lấy session chat của user với một chatflow cụ thể (direct DB connection)
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        # Lấy session
        cursor.execute("""
            SELECT * FROM user_chat_sessions
            WHERE user_id = %s AND chatflow_id = %s
        """, (user_id, chatflow_id))

        result = cursor.fetchone()

        if not result:
            raise HTTPException(status_code=404, detail="Session not found")

        # Cập nhật last_accessed
        now = datetime.now()
        cursor.execute("""
            UPDATE user_chat_sessions
            SET last_accessed = %s, updated_at = %s
            WHERE user_id = %s AND chatflow_id = %s
        """, (now, now, user_id, chatflow_id))

        conn.commit()

        # Convert to response format
        response_data = dict(result)
        if response_data.get('session_data'):
            response_data['session_data'] = json.loads(response_data['session_data'])

        return response_data

    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error getting session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            conn.close()

@router.get("/user/{user_id}", response_model=list[UserChatSessionResponse])
def get_user_sessions_direct(user_id: int):
    """
    Lấy tất cả sessions chat của một user (direct DB connection)
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT * FROM user_chat_sessions
            WHERE user_id = %s
            ORDER BY last_accessed DESC
        """, (user_id,))

        results = cursor.fetchall()

        # Convert to response format
        response_data = []
        for result in results:
            data = dict(result)
            if data.get('session_data'):
                data['session_data'] = json.loads(data['session_data'])
            response_data.append(data)

        return response_data

    except Exception as e:
        print(f"Error getting user sessions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            conn.close()

@router.put("/user/{user_id}/chatflow/{chatflow_id}")
def update_session_direct(user_id: int, chatflow_id: int, update_data: UserChatSessionUpdate):
    """
    Cập nhật session chat của user với chatflow (direct DB connection)
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        # Kiểm tra session tồn tại
        cursor.execute("""
            SELECT * FROM user_chat_sessions
            WHERE user_id = %s AND chatflow_id = %s
        """, (user_id, chatflow_id))

        existing = cursor.fetchone()

        if not existing:
            raise HTTPException(status_code=404, detail="Session not found")

        # Chuẩn bị dữ liệu cập nhật
        update_dict = {'updated_at': datetime.now()}

        if update_data.conversation_id is not None:
            update_dict['conversation_id'] = update_data.conversation_id
        if update_data.session_data is not None:
            update_dict['session_data'] = json.dumps(update_data.session_data)
        if update_data.last_accessed is not None:
            update_dict['last_accessed'] = update_data.last_accessed
        else:
            update_dict['last_accessed'] = datetime.now()

        # Build dynamic update query
        set_parts = []
        values = []
        for key, value in update_dict.items():
            set_parts.append(f"{key} = %s")
            values.append(value)

        values.extend([user_id, chatflow_id])

        query = f"""
            UPDATE user_chat_sessions
            SET {', '.join(set_parts)}
            WHERE user_id = %s AND chatflow_id = %s
            RETURNING *
        """

        cursor.execute(query, values)
        result = cursor.fetchone()
        conn.commit()

        # Convert to response format
        response_data = dict(result)
        if response_data.get('session_data'):
            response_data['session_data'] = json.loads(response_data['session_data'])

        return response_data

    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            conn.close()

@router.delete("/user/{user_id}/chatflow/{chatflow_id}")
def delete_session_direct(user_id: int, chatflow_id: int):
    """
    Xóa session chat của user với chatflow (direct DB connection)
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            DELETE FROM user_chat_sessions
            WHERE user_id = %s AND chatflow_id = %s
            RETURNING *
        """, (user_id, chatflow_id))

        result = cursor.fetchone()
        conn.commit()

        if not result:
            raise HTTPException(status_code=404, detail="Session not found")

        return {"message": "Session deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deleting session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            conn.close()
