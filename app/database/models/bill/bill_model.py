# database/models/bill/bill_model.py
from sqlalchemy import Column, Integer, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from database.db_manager import Base

class BillModel(Base):
    __tablename__ = "bill"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    invoice_account_id = Column(Integer, ForeignKey("invoice_account.id"), nullable=False)
    date = Column(Date, nullable=False)
    balance = Column(Float, nullable=False)

    # Relación: Una factura cerrada pertenece a una cuenta de facturación
    invoice_account = relationship("InvoiceAccountModel", back_populates="bills")
