from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from database.db_manager import Base

class OpenAccountModel(Base):
    __tablename__ = "open_account"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    balance = Column(Float, nullable=False, default=0.0)

    # Relación 1 a 1 con Client
    client_id = Column(Integer, ForeignKey("client.id"), unique=True, nullable=True)
    client = relationship("ClientModel", back_populates="open_account")
    # En OpenAccountModel
    movements = relationship("MovementModel", back_populates="open_account")