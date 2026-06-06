from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.auth.jwt import get_current_user, require_user
from app.datasets.manager import dataset_manager
from app.db.database import get_db
from app.db.models import User
from app.models.schemas import DatasetInfo

router = APIRouter(prefix="/api/datasets", tags=["datasets"])


@router.get("", response_model=list[DatasetInfo])
def list_datasets(
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
) -> list[DatasetInfo]:
    return dataset_manager.list_datasets(db, user)


@router.get("/{dataset_id}", response_model=DatasetInfo)
def get_dataset(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
) -> DatasetInfo:
    try:
        return dataset_manager.get_info(db, dataset_id, user)
    except KeyError:
        raise HTTPException(status_code=404, detail="Dataset not found")
    except PermissionError:
        raise HTTPException(status_code=403, detail="Access denied")


@router.post("/upload", response_model=DatasetInfo)
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
) -> DatasetInfo:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Empty file")
    try:
        return dataset_manager.upload(db, user, file.filename, content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{dataset_id}")
def delete_dataset(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
) -> dict:
    try:
        dataset_manager.delete(db, dataset_id, user)
        return {"ok": True}
    except KeyError:
        raise HTTPException(status_code=404, detail="Dataset not found")
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
