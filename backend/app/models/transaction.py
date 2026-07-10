from sqlalchemy import Column, String, Float, DateTime, Integer, Text
from app.config.db_config import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(64), index=True, nullable=False, default="default")
    date = Column(DateTime, nullable=True)
    time = Column(String(32), nullable=True)
    description = Column(Text, nullable=True)
    type_ = Column("type", String(16), nullable=True)  # CREDIT / DEBIT
    amount = Column(Float, nullable=True)
    transaction_id = Column(String(128), nullable=True, index=True)
    paid_by = Column(String(256), nullable=True)
    paid_to = Column(String(256), nullable=True)
    category = Column(String(64), nullable=True)
    source_file = Column(String(512), nullable=True)  # original PDF/CSV filename
