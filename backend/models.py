
from sqlalchemy import Column, Integer, String, Float
from database import Base


class Transaction(Base):

    __tablename__ = "transactions"

    # Database primary key
    id = Column(Integer, primary_key=True, index=True)

    # Existing backend fields
    transaction_id = Column(String, index=True, nullable=False)
    amount = Column(Float, nullable=False)
    timestamp = Column(String)
    transaction_type = Column(String)

    # Additional fields required by Person 1's ML model
    step = Column(Integer)
    type = Column(String)
    nameOrig = Column(String)
    nameDest = Column(String)

    # ML prediction results
    risk_score = Column(Float, nullable=True)
    risk_label = Column(String, nullable=True)

