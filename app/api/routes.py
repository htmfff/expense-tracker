from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import Category, Transaction, User
from ..schemas import (
    CategoryCreate,
    CategoryOut,
    SummaryOut,
    TokenOut,
    TransactionCreate,
    TransactionOut,
    UserLogin,
    UserRegister,
)
from ..security import create_token, hash_password, verify_password
from ..services.defaults import DEFAULT_CATEGORIES

router = APIRouter()


@router.post("/api/auth/register", response_model=TokenOut, status_code=201)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    exists = db.execute(select(User).where(User.email == payload.email)).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=409, detail="Email уже занят")
    user = User(email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.flush()
    for name, kind in DEFAULT_CATEGORIES:
        db.add(Category(user_id=user.id, name=name, kind=kind))
    db.commit()
    db.refresh(user)
    return TokenOut(access_token=create_token(user.id))


@router.post("/api/auth/login", response_model=TokenOut)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.execute(select(User).where(User.email == payload.email)).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    return TokenOut(access_token=create_token(user.id))


@router.post("/api/categories", response_model=CategoryOut, status_code=201)
def create_category(
    payload: CategoryCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    category = Category(user_id=user.id, name=payload.name, kind=payload.kind)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.get("/api/categories", response_model=list[CategoryOut])
def list_categories(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.execute(
        select(Category).where(Category.user_id == user.id).order_by(Category.name)
    ).scalars().all()


@router.post("/api/transactions", response_model=TransactionOut, status_code=201)
def create_transaction(
    payload: TransactionCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.category_id:
        category = db.get(Category, payload.category_id)
        if category is None or category.user_id != user.id:
            raise HTTPException(status_code=404, detail="Категория не найдена")
    tx = Transaction(
        user_id=user.id,
        category_id=payload.category_id,
        amount=payload.amount,
        note=payload.note,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx


@router.get("/api/transactions", response_model=list[TransactionOut])
def list_transactions(
    category_id: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(Transaction).where(Transaction.user_id == user.id)
    if category_id:
        stmt = stmt.where(Transaction.category_id == category_id)
    return db.execute(stmt.order_by(Transaction.created_at.desc()).limit(200)).scalars().all()


@router.delete("/api/transactions/{tx_id}", status_code=204)
def delete_transaction(
    tx_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tx = db.get(Transaction, tx_id)
    if tx is None or tx.user_id != user.id:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    db.delete(tx)
    db.commit()


@router.get("/api/summary", response_model=SummaryOut)
def summary(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    transactions = db.execute(
        select(Transaction).where(Transaction.user_id == user.id)
    ).scalars().all()

    by_category: dict[str, float] = {}
    total_expenses = 0.0
    total_income = 0.0
    for tx in transactions:
        kind = tx.category.kind if tx.category else "expense"
        if kind == "income":
            total_income += tx.amount
        else:
            total_expenses += tx.amount
            name = tx.category.name if tx.category else "без категории"
            by_category[name] = by_category.get(name, 0) + tx.amount

    monthly: dict[str, float] = {}
    for tx in transactions:
        if tx.created_at:
            key = tx.created_at.strftime("%Y-%m")
            monthly[key] = monthly.get(key, 0) + tx.amount

    return SummaryOut(
        total_expenses=round(total_expenses, 2),
        total_income=round(total_income, 2),
        balance=round(total_income - total_expenses, 2),
        by_category={k: round(v, 2) for k, v in by_category.items()},
        monthly=[{"month": k, "amount": round(v, 2)} for k, v in sorted(monthly.items())],
    )