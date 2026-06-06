from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth.jwt import get_current_user
from app.chat.service import chat_service
from app.datasets.manager import dataset_manager
from app.db.database import get_db
from app.db.models import User
from app.models.schemas import ChatMessageOut, ChatSessionOut

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/sessions/{dataset_id}", response_model=list[ChatSessionOut])
def list_sessions(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
) -> list[ChatSessionOut]:
    try:
        record = dataset_manager.get_record(db, dataset_id)
        if not dataset_manager.can_access(record, user):
            raise HTTPException(status_code=403, detail="Access denied")
    except KeyError:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return chat_service.list_sessions(db, dataset_id, user)


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageOut])
def get_session_messages(
    session_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
) -> list[ChatMessageOut]:
    try:
        messages = chat_service.get_messages(db, session_id)
        return messages
    except KeyError:
        raise HTTPException(status_code=404, detail="Session not found")
