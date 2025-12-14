from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .models import Sweet
from .schemas import SweetCreate
from .auth import get_current_user, get_db

router = APIRouter(prefix="/api/sweets")

@router.post("")
def add_sweet(sweet: SweetCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role != "admin":
        raise HTTPException(status_code=403)
    s = Sweet(**sweet.dict())
    db.add(s)
    db.commit()
    return s

@router.get("")
def list_sweets(db: Session = Depends(get_db)):
    return db.query(Sweet).all()

@router.post("/{id}/purchase")
def purchase(id: int, db: Session = Depends(get_db)):
    sweet = db.query(Sweet).get(id)
    if sweet.quantity <= 0:
        raise HTTPException(status_code=400, detail="Out of stock")
    sweet.quantity -= 1
    db.commit()
    return sweet
