from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services import demo_service

router = APIRouter(prefix="/api/v1/demo", tags=["Demo Mode"])


@router.get("/status")
def demo_status(db: Session = Depends(get_db)):
    return demo_service.get_demo_status(db)


@router.post("/load")
def load_demo(db: Session = Depends(get_db)):
    return demo_service.load_demo(db, reset_first=False)


@router.post("/reset")
def reset_demo(db: Session = Depends(get_db)):
    return demo_service.reset_demo(db)
