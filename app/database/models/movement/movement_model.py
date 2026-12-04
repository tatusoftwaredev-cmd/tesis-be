from sqlalchemy import Column, Integer, Float, String, Text, Date, Enum, ForeignKey
from sqlalchemy.orm import relationship
from database.db_manager import Base
import enum

class MovementType(enum.Enum):
    TICKET = "TICKET"
    PAGO = "PAGO"
    GASTO = "GASTO"
    INGRESO = "INGRESO"
    AJUSTE = "AJUSTE"

class MovementModel(Base):
    __tablename__ = "movement"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    type = Column(Enum(MovementType), nullable=False)
    movement_date = Column(Date, nullable=False)
    amount = Column(Float, nullable=False)
    value = Column(Integer, nullable=False)  # 1 o -1
    description = Column(Text, nullable=True)
    number = Column(String, nullable=True)

    # Relaciones: una cuenta puede tener muchos movimientos
    open_account_id = Column(Integer, ForeignKey("open_account.id"), nullable=True)
    invoice_account_id = Column(Integer, ForeignKey("invoice_account.id"), nullable=True)

    open_account = relationship("OpenAccountModel", back_populates="movements")
    invoice_account = relationship("InvoiceAccountModel", back_populates="movements")
    register_id = Column(Integer, ForeignKey("register.id"), nullable=True)
    register = relationship("RegisterModel", back_populates="movements")
