# routers/chatflows.py
from fastapi import APIRouter, HTTPException, Depends
from supabase_client import supabase
from models import ChatflowCreate, ChatflowUpdate

router = APIRouter(
    prefix="/chatflows",
    tags=["Chatflows"],
)

@router.post("/", status_code=201)
def create_new_chatflow(chatflow: ChatflowCreate):
    try:
        data, count = supabase.table('chatflows').insert(chatflow.dict()).execute()
        return data[1][0]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/")
def list_all_chatflows():
    try:
        data, count = supabase.table('chatflows').select('*').order('id').execute()
        return data[1]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{chatflow_id}")
def update_a_chatflow(chatflow_id: int, chatflow: ChatflowUpdate):
    try:
        data, count = supabase.table('chatflows').update(chatflow.dict(exclude_unset=True)).eq('id', chatflow_id).execute()
        if not data[1]:
            raise HTTPException(status_code=404, detail="Chatflow not found")
        return data[1][0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{chatflow_id}", status_code=204)
def delete_a_chatflow(chatflow_id: int):
    try:
        data, count = supabase.table('chatflows').delete().eq('id', chatflow_id).execute()
        if not data[1]:
            raise HTTPException(status_code=404, detail="Chatflow not found")
        return {"ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))