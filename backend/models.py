
from sqlalchemy import Column, Integer, String, Float
from database import Base


class Transaction(Base):

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)

    transaction_id = Column(String, index=True, nullable=False)
    amount = Column(Float, nullable=False)
    timestamp = Column(String)
    transaction_type = Column(String)

    # ML prediction fields
    risk_score = Column(Float, nullable=True)
    risk_label = Column(String, nullable=True)
