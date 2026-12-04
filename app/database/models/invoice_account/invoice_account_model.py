from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from database.db_manager import Base

class InvoiceAccountModel(Base):
    __tablename__ = "invoice_account"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    balance = Column(Float, nullable=False, default=0.0)

    # Relación 1 a 1 con Client
    client_id = Column(Integer, ForeignKey("client.id"), unique=True, nullable=True)
    client = relationship("ClientModel", back_populates="invoice_account")
    # En InvoiceAccountModel
    movements = relationship("MovementModel", back_populates="invoice_account")

    bills = relationship("BillModel", back_populates="invoice_account", cascade="all, delete-orphan")