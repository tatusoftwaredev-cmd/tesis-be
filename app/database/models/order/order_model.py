from sqlalchemy import Column, Integer, Float, Date, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from database.db_manager import Base
import enum

class OrderStatus(enum.Enum):
    PENDING = "PENDING"
    RECEIVED = "RECEIVED"
    CANCELED = "CANCELED"

class OrderModel(Base):
    __tablename__ = "order"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_date = Column(Date, nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING, nullable=False)
    was_corrected = Column(Boolean, default=False, nullable=False)

    bundle_amount = Column(Float, nullable=True)
    bundle_size = Column(Float, nullable=True)
    bundle_unit = Column(Float, nullable=True)
    kilo_amount = Column(Float, nullable=True)
    unit_amount = Column(Float, nullable=True)

    # Relaciones
    supplier_id = Column(Integer, ForeignKey("supplier.id"), nullable=False)
    supplier = relationship("SupplierModel", back_populates="orders")

    product_id = Column(Integer, ForeignKey("product.id"), nullable=False)
    product = relationship("ProductModel", back_populates="orders")