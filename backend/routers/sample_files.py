import pandas as pd
import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import tempfile

router = APIRouter(
    prefix="/sample-files",
    tags=["Sample Files"]
)

@router.get("/bulk-upload-template")
def download_bulk_upload_template():
    """
    Tải file mẫu Excel cho việc upload nhân viên hàng loạt.
    """
    try:
        # Tạo dữ liệu mẫu
        sample_data = {
            'username': ['nguyenvana', 'tranthib', 'levanc', 'phamthid'],
            'email': ['nguyenvana@company.com', 'tranthib@company.com', 'levanc@company.com', 'phamthid@company.com'],
            'password': ['123456', '123456', '123456', '123456'],
            'full_name': ['Nguyễn Văn A', 'Trần Thị B', 'Lê Văn C', 'Phạm Thị D'],
            'department': ['Kỹ thuật', 'Kinh doanh', 'Nhân sự', 'Tài chính']
        }

        df = pd.DataFrame(sample_data)

        # Tạo file tạm thời
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
            df.to_excel(tmp_file.name, index=False)
            tmp_file_path = tmp_file.name

        # Trả về file
        return FileResponse(
            path=tmp_file_path,
            filename="bulk_upload_template.xlsx",
            media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    except Exception as e:
        print(f"Error creating sample file: {str(e)}")
        raise HTTPException(status_code=500, detail="Không thể tạo file mẫu")
