# Hướng dẫn Session Management và Conversation Restoration

## Tổng quan

Hệ thống này cung cấp khả năng khôi phục cuộc hội thoại khi user đăng nhập từ thiết bị/browser khác thông qua việc quản lý session và conversation ID.

## Luồng hoạt động

### 1. User lần đầu truy cập chatbot

```
User click chatbot → Frontend gọi API → Backend tạo session → Trả về session info
```

**Chi tiết:**
- Frontend gọi: `POST /api/v1/user-chat-sessions/initialize-session`
- Backend kiểm tra session tồn tại cho (user_id, chatflow_id)
- Nếu chưa có: Tạo session mới với thông tin cơ bản
- Nếu đã có: Cập nhật `last_accessed`

### 2. User bắt đầu chat

```
User gửi tin nhắn → Chat history được lưu → Session được cập nhật
```

**Chi tiết:**
- Khi user gửi tin nhắn đầu tiên, `conversation_id` từ Dify được lưu
- Chat history được tạo trong bảng `chat_history`
- Session được cập nhật với `conversation_id` và thông tin chat

### 3. User đăng nhập từ thiết bị khác

```
User login → Load sessions → Sync conversation ID → Khôi phục chat
```

**Chi tiết:**
- Frontend load tất cả sessions của user
- Hiển thị danh sách các cuộc hội thoại gần đây
- User chọn session → Load conversation ID → Sync với Dify

## API Endpoints

### Khởi tạo Session
```http
POST /api/v1/user-chat-sessions/initialize-session
Content-Type: application/json

{
  "user_id": 8,
  "chatflow_id": 1,
  "conversation_id": "conv_123456"  // Optional
}
```

**Response:**
```json
{
  "message": "Session created successfully",
  "session": {
    "id": 1,
    "user_id": 8,
    "chatflow_id": 1,
    "conversation_id": "conv_123456",
    "last_accessed": "2025-09-04T10:30:00Z",
    "created_at": "2025-09-04T10:30:00Z",
    "session_data": {
      "initialized_at": "2025-09-04T10:30:00Z",
      "device_info": "web_browser",
      "first_access": true
    }
  },
  "created": true
}
```

### Lấy Sessions của User
```http
GET /api/v1/user-chat-sessions/user/{user_id}
```

**Response:**
```json
[
  {
    "id": 1,
    "user_id": 8,
    "chatflow_id": 1,
    "conversation_id": "conv_123456",
    "last_accessed": "2025-09-04T10:30:00Z",
    "session_data": { ... }
  }
]
```

### Lấy Session cụ thể
```http
GET /api/v1/user-chat-sessions/user/{user_id}/chatflow/{chatflow_id}
```

### Cập nhật Session
```http
PUT /api/v1/user-chat-sessions/user/{user_id}/chatflow/{chatflow_id}
Content-Type: application/json

{
  "conversation_id": "new_conv_id",
  "session_data": { ... }
}
```

## Cơ sở dữ liệu

### Bảng user_chat_sessions

| Column | Type | Description |
|--------|------|-------------|
| id | SERIAL | Primary key |
| user_id | INTEGER | FK to users table |
| chatflow_id | INTEGER | FK to chatflows table |
| conversation_id | VARCHAR | Dify conversation ID |
| session_data | JSONB | Additional session data |
| last_accessed | TIMESTAMP | Last access time |
| created_at | TIMESTAMP | Creation time |
| updated_at | TIMESTAMP | Last update time |

### Bảng chat_history

| Column | Type | Description |
|--------|------|-------------|
| id | SERIAL | Primary key |
| name_app | VARCHAR | Chatflow name |
| user_message | TEXT | User's message |
| bot_response | TEXT | Bot's response |
| user_id | INTEGER | FK to users table |
| conversation_id | VARCHAR | Dify conversation ID |
| created_at | TIMESTAMP | Message timestamp |

## Frontend Integration

### 1. Khi user chọn chatbot
```javascript
const handleSelectChatflow = async (chatflow) => {
  // 1. Khởi tạo session
  await initializeUserSession(userId, chatflow.id);

  // 2. Load session từ server
  const session = await loadUserSession(userId, chatflow.id);

  // 3. Sử dụng conversation_id nếu có
  if (session?.conversation_id) {
    setCurrentConversationId(session.conversation_id);
  } else {
    // Tạo conversation_id mới
    const newConvId = `conv_${userId}_${chatflow.id}_${Date.now()}`;
    setCurrentConversationId(newConvId);
    await initializeUserSession(userId, chatflow.id, newConvId);
  }
};
```

### 2. Sync từ Dify iframe
```javascript
const syncConversationFromIframe = async (detectedConversationId) => {
  if (detectedConversationId !== currentConversationId) {
    setCurrentConversationId(detectedConversationId);
    await initializeUserSession(userId, chatflowId, detectedConversationId);
  }
};
```

## Testing

Chạy test script:
```bash
python test_session_init.py
```

## Troubleshooting

### 1. Session không được tạo
- Kiểm tra user_id và chatflow_id có hợp lệ
- Kiểm tra database connection
- Xem server logs

### 2. Conversation ID không sync
- Kiểm tra Dify iframe có gửi message đúng format
- Kiểm tra frontend event listener
- Xem browser console logs

### 3. Chat history không load
- Kiểm tra conversation_id có đúng
- Kiểm tra bảng chat_history có data
- Xem network requests trong browser dev tools

## Performance Considerations

1. **Database Indexes**: Đảm bảo có index trên (user_id, chatflow_id)
2. **Session Cleanup**: Xóa sessions cũ sau thời gian nhất định
3. **Caching**: Cache session data trong Redis nếu cần
4. **Pagination**: Phân trang khi load nhiều sessions

## Security

1. **User Isolation**: Chỉ user sở hữu session mới có thể truy cập
2. **Session Validation**: Validate conversation_id format
3. **Rate Limiting**: Giới hạn số lượng API calls
4. **Audit Logging**: Log tất cả session operations
