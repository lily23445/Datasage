from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.analytics.executor import analytics_executor
from app.auth.jwt import get_current_user
from app.chat.service import chat_service
from app.datasets.manager import dataset_manager
from app.db.database import get_db
from app.db.models import User
from app.intent.engine import intent_engine
from app.models.schemas import AnalyzeRequest, AnalyzeResponse
from app.validation.validator import validate_intent

router = APIRouter(prefix="/api/datasets", tags=["analyze"])


@router.post("/{dataset_id}/analyze", response_model=AnalyzeResponse)
def analyze_dataset(
    dataset_id: str,
    body: AnalyzeRequest,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
) -> AnalyzeResponse:
    try:
        record = dataset_manager.get_record(db, dataset_id)
        if not dataset_manager.can_access(record, user):
            raise HTTPException(status_code=403, detail="Access denied")
        info = dataset_manager.get_info(db, dataset_id, user)
        df = dataset_manager.get_dataframe(db, dataset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Dataset not found")
    except PermissionError:
        raise HTTPException(status_code=403, detail="Access denied")

    session = chat_service.get_or_create_session(
        db, record, user, body.session_id
    )
    history = chat_service.get_history(db, session.id)

    columns = [c.model_dump() for c in info.columns]
    plan = intent_engine.parse(body.question, columns, history=history)
    plan = validate_intent(plan, df)
    result = analytics_executor.execute(df, plan)
    result.session_id = session.id

    chat_service.save_exchange(db, session, body.question, result)
    return result
