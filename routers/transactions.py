from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Transaction, User
from schemas import TransactionCreate, TransactionResponse, TransactionType
from security import get_current_user

router = APIRouter(prefix='/transactions', tags=['Transactions'])


def find_transaction(db, transaction_id, user_id):
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id, Transaction.owner_id == user_id
    ).first()
    if transaction is None:
        raise HTTPException(404, 'Transaction not found')
    return transaction


@router.post('', response_model=TransactionResponse, status_code=201)
def create_transaction(data: TransactionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    transaction = Transaction(**data.model_dump(), owner_id=user.id)
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


@router.get('', response_model=list[TransactionResponse])
def get_transactions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Transaction).filter(Transaction.owner_id == user.id).order_by(Transaction.id).all()


@router.get('/filter', response_model=list[TransactionResponse])
def filter_transactions(
    type: TransactionType | None = None,
    category: str | None = None,
    minimum_amount: float | None = Query(default=None, ge=0, allow_inf_nan=False),
    maximum_amount: float | None = Query(default=None, ge=0, allow_inf_nan=False),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if minimum_amount is not None and maximum_amount is not None and minimum_amount > maximum_amount:
        raise HTTPException(422, 'minimum_amount cannot be greater than maximum_amount')
    query = db.query(Transaction).filter(Transaction.owner_id == user.id)
    if type is not None:
        query = query.filter(Transaction.type == type)
    if category is not None:
        query = query.filter(Transaction.category == category)
    if minimum_amount is not None:
        query = query.filter(Transaction.amount >= minimum_amount)
    if maximum_amount is not None:
        query = query.filter(Transaction.amount <= maximum_amount)
    return query.order_by(Transaction.id).all()


@router.get('/{transaction_id}', response_model=TransactionResponse)
def get_transaction(transaction_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return find_transaction(db, transaction_id, user.id)


@router.put('/{transaction_id}', response_model=TransactionResponse)
def update_transaction(transaction_id: int, data: TransactionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    transaction = find_transaction(db, transaction_id, user.id)
    transaction.title = data.title
    transaction.amount = data.amount
    transaction.type = data.type
    transaction.category = data.category
    transaction.date = data.date
    db.commit()
    db.refresh(transaction)
    return transaction


@router.delete('/{transaction_id}', status_code=200)
def delete_transaction(transaction_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    transaction = find_transaction(db, transaction_id, user.id)
    db.delete(transaction)
    db.commit()
    return {'message': 'Transaction deleted successfully'}
