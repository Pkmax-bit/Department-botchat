# Script Setup và Test Conversation Sync
# Chạy các lệnh này theo thứ tự

echo "=== BƯỚC 1: CÀI ĐẶT DEPENDENCIES ==="
# pip install -r requirements.txt

echo "=== BƯỚC 2: CẤU HÌNH ENVIRONMENT VARIABLES ==="
# Tạo file .env với nội dung:
cat > .env << EOF
DIFY_API_BASE_URL=https://api.dify.ai/v1
DIFY_API_KEY=your_dify_api_key_here
DATABASE_URL=postgresql://user:password@localhost/dbname
SESSION_TIMEOUT_HOURS=24
MAX_SESSIONS_PER_USER=10
EOF

echo "=== BƯỚC 3: TẠO DATABASE TABLES ==="
# Chạy script tạo bảng
python create_user_chat_sessions_table.py

echo "=== BƯỚC 4: TEST BACKEND API ==="
# Test các API endpoints
python test_session_management.py

echo "=== BƯỚC 5: START BACKEND SERVER ==="
# Khởi động server
python run.py

echo "=== BƯỚC 6: TEST FRONTEND ==="
# Mở browser và test
# 1. Login vào hệ thống
# 2. Chọn một chatbot
# 3. Chat vài tin nhắn
# 4. Đăng xuất và login lại
# 5. Kiểm tra conversation có được khôi phục không

echo "=== BƯỚC 7: TEST CROSS-DEVICE SYNC ==="
# 1. Mở browser tab 1, login và chat
# 2. Mở browser tab 2 (hoặc thiết bị khác), login cùng tài khoản
# 3. Kiểm tra conversation có sync không
# 4. Chat trên tab 2, kiểm tra tab 1 có update không

echo "=== HOÀN THÀNH ==="
echo "Hệ thống conversation sync đã được setup thành công!"
