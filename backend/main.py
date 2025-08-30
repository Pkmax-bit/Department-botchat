# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import users, chatflows

app = FastAPI(title="Admin Management API")

# Cấu hình CORS để frontend có thể gọi API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"], # Cho phép frontend của bạn
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Thêm các router vào ứng dụng
app.include_router(users.router, prefix="/api/v1")
app.include_router(chatflows.router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "Welcome to the Admin API"}