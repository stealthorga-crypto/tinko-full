from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models import User, Transaction
from app.config.razorpay_client import get_razorpay_client

router = APIRouter(prefix="/v1/payments/razorpay", tags=["payments"])

class OrderCreateRequest(BaseModel):
    amount: int  # in paise
    currency: str = "INR"
    receipt: str = None
    notes: dict = {}

@router.post("/create_order")
def create_razorpay_order(
    order_req: OrderCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user.org_id:
        raise HTTPException(status_code=400, detail="User not in organization")

    try:
        client = get_razorpay_client(current_user.org_id, db)
        
        data = {
            "amount": order_req.amount,
            "currency": order_req.currency,
            "receipt": order_req.receipt,
            "notes": order_req.notes
        }
        
        order = client.order.create(data=data)
        
        # Log transaction placeholder
        txn = Transaction(
            transaction_ref=order['id'], # Using order_id as ref for now
            amount=order['amount'],
            currency=order['currency'],
            org_id=current_user.org_id,
            razorpay_order_id=order['id'],
            description="Manual Order"
        )
        db.add(txn)
        db.commit()

        return {
            "order_id": order['id'],
            "amount": order['amount'],
            "currency": order['currency'],
            "status": order['status']
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{order_id}")
def get_order_status(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user.org_id:
        raise HTTPException(status_code=400, detail="User not in organization")

    try:
        client = get_razorpay_client(current_user.org_id, db)
        order = client.order.fetch(order_id)
        return order
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
