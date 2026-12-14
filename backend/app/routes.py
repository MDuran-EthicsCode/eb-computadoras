from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Record
from app.schemas import RecordCreate, RecordRead, RecordUpdate

router = APIRouter(prefix='/api/product', tags=['product'])


def _get_or_404(db: Session, record_id: int) -> Record:
    record = db.get(Record, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Record not found')
    return record


def _commit(db: Session) -> None:
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Database error while saving the record',
        )


@router.get('', response_model=list[RecordRead])
def list_records(db: Session = Depends(get_db)) -> list[Record]:
    return list(db.scalars(select(Record).order_by(Record.id)).all())


@router.get('/{record_id}', response_model=RecordRead)
def get_record(record_id: int, db: Session = Depends(get_db)) -> Record:
    return _get_or_404(db, record_id)


@router.post('', response_model=RecordRead, status_code=status.HTTP_201_CREATED)
def create_record(payload: RecordCreate, db: Session = Depends(get_db)) -> Record:
    record = Record(**payload.model_dump())
    db.add(record)
    _commit(db)
    db.refresh(record)
    return record


@router.put('/{record_id}', response_model=RecordRead, status_code=status.HTTP_200_OK)
def update_record(record_id: int, payload: RecordUpdate, db: Session = Depends(get_db)) -> Record:
    record = _get_or_404(db, record_id)
    for key, value in payload.model_dump().items():
        setattr(record, key, value)
    _commit(db)
    db.refresh(record)
    return record


@router.delete('/{record_id}', status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_record(record_id: int, db: Session = Depends(get_db)) -> Response:
    record = _get_or_404(db, record_id)
    db.delete(record)
    _commit(db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
