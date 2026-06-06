import json
import shutil
import uuid
from pathlib import Path

import pandas as pd
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.config import settings
from app.db.models import Dataset, User
from app.models.schemas import ColumnInfo, DatasetInfo


class DatasetManager:
    def __init__(self) -> None:
        self._upload_dir = Path(settings.upload_dir)
        self._data_dir = Path(settings.data_dir)
        self._upload_dir.mkdir(parents=True, exist_ok=True)

    def _infer_dtype(self, series: pd.Series) -> str:
        if pd.api.types.is_datetime64_any_dtype(series):
            return "datetime"
        if pd.api.types.is_numeric_dtype(series):
            return "numeric"
        if pd.api.types.is_bool_dtype(series):
            return "boolean"
        return "text"

    def _build_column_info(self, df: pd.DataFrame) -> list[ColumnInfo]:
        columns: list[ColumnInfo] = []
        for col in df.columns:
            series = df[col]
            samples = series.dropna().astype(str).head(3).tolist()
            columns.append(
                ColumnInfo(
                    name=str(col),
                    dtype=self._infer_dtype(series),
                    sample_values=samples,
                    null_count=int(series.isna().sum()),
                    unique_count=int(series.nunique()),
                )
            )
        return columns

    def _file_path(self, filename: str) -> Path:
        return self._upload_dir / filename

    def _load_df(self, record: Dataset) -> pd.DataFrame:
        path = self._file_path(record.filename)
        if not path.exists():
            raise KeyError(f"File for dataset {record.id} not found")
        df = pd.read_csv(path)
        for col in df.columns:
            if col.lower() in ("date", "timestamp", "created_at", "order_date"):
                try:
                    df[col] = pd.to_datetime(df[col])
                except (ValueError, TypeError):
                    pass
        return df

    def ensure_demo(self, db: Session) -> None:
        existing = db.query(Dataset).filter(Dataset.is_demo.is_(True)).first()
        if existing:
            return
        demo_path = self._data_dir / "demo_sales.csv"
        if not demo_path.exists():
            return
        demo_id = "demo-sales"
        dest = self._upload_dir / f"{demo_id}.csv"
        if not dest.exists():
            shutil.copy(demo_path, dest)
        df = pd.read_csv(dest)
        record = Dataset(
            id=demo_id,
            user_id=None,
            name="Demo Sales Data",
            filename=f"{demo_id}.csv",
            is_demo=True,
            row_count=len(df),
            column_count=len(df.columns),
        )
        db.add(record)
        db.commit()

    def get_record(self, db: Session, dataset_id: str) -> Dataset:
        record = db.get(Dataset, dataset_id)
        if not record:
            raise KeyError(f"Dataset {dataset_id} not found")
        return record

    def can_access(self, record: Dataset, user: User | None) -> bool:
        if record.is_demo:
            return True
        if user and record.user_id == user.id:
            return True
        return False

    def get_dataframe(self, db: Session, dataset_id: str) -> pd.DataFrame:
        return self._load_df(self.get_record(db, dataset_id))

    def _to_info(self, record: Dataset) -> DatasetInfo:
        df = self._load_df(record)
        preview = json.loads(
            df.head(10).astype(object).where(pd.notna(df.head(10)), None).to_json(
                orient="records", date_format="iso"
            )
        )
        return DatasetInfo(
            id=record.id,
            name=record.name,
            row_count=len(df),
            column_count=len(df.columns),
            columns=self._build_column_info(df),
            preview=preview,
            is_demo=record.is_demo,
        )

    def list_datasets(self, db: Session, user: User | None) -> list[DatasetInfo]:
        self.ensure_demo(db)
        q = db.query(Dataset)
        if user:
            q = q.filter(or_(Dataset.is_demo.is_(True), Dataset.user_id == user.id))
        else:
            q = q.filter(Dataset.is_demo.is_(True))
        return [self._to_info(r) for r in q.order_by(Dataset.created_at.desc()).all()]

    def get_info(self, db: Session, dataset_id: str, user: User | None) -> DatasetInfo:
        record = self.get_record(db, dataset_id)
        if not self.can_access(record, user):
            raise PermissionError("Access denied")
        return self._to_info(record)

    def upload(
        self, db: Session, user: User, filename: str, content: bytes
    ) -> DatasetInfo:
        if not filename.lower().endswith(".csv"):
            raise ValueError("Only CSV files are supported")
        dataset_id = str(uuid.uuid4())[:8]
        dest = self._upload_dir / f"{dataset_id}.csv"
        dest.write_bytes(content)
        df = pd.read_csv(dest)
        display_name = Path(filename).stem.replace("_", " ").replace("-", " ").title()
        record = Dataset(
            id=dataset_id,
            user_id=user.id,
            name=display_name,
            filename=f"{dataset_id}.csv",
            is_demo=False,
            row_count=len(df),
            column_count=len(df.columns),
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return self._to_info(record)

    def delete(self, db: Session, dataset_id: str, user: User) -> None:
        record = self.get_record(db, dataset_id)
        if record.is_demo:
            raise PermissionError("Cannot delete demo dataset")
        if record.user_id != user.id:
            raise PermissionError("Access denied")
        path = self._file_path(record.filename)
        if path.exists():
            path.unlink()
        db.delete(record)
        db.commit()


dataset_manager = DatasetManager()
