from sqlalchemy import CheckConstraint, Column, Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(254), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    transactions = relationship('Transaction', back_populates='owner')


class Transaction(Base):
    __tablename__ = 'transactions'
    __table_args__ = (
        CheckConstraint('amount > 0', name='positive_amount'),
        CheckConstraint("type IN ('income', 'expense')", name='valid_type'),
    )

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    amount = Column(Float, nullable=False)
    type = Column(String(7), nullable=False)
    category = Column(String(100), nullable=False)
    date = Column(Date, nullable=False)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    owner = relationship('User', back_populates='transactions')
