from sqlalchemy import Column, Integer, String, Enum
from sqlalchemy.orm import relationship
from database.db_manager import Base
import enum

class VatStatus(enum.Enum):
    RI = "Responsable Inscripto"
    MO = "Monotributista"
    EX = "Exento"
    CF = "Consumidor Final"

class ClientModel(Base):
    __tablename__ = "client"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    client_name = Column(String, unique=True, nullable=False)
    phone_number = Column(String, nullable=True)
    client_email = Column(String, unique=True, nullable=False)

    # Nuevo código único del cliente (CUIT/CUIL)
    client_code = Column(String, unique=True, nullable=False)

    # Condición frente al IVA
    vat_status = Column(Enum(VatStatus), nullable=False)

    # Relaciones 1 a 1
    invoice_account = relationship("InvoiceAccountModel", uselist=False, back_populates="client")
    open_account = relationship("OpenAccountModel", uselist=False, back_populates="client")
