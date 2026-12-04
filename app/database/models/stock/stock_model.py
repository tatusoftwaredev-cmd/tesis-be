from sqlalchemy import Column, Integer, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from database.db_manager import Base

class StockModel(Base):
    __tablename__ = "stock"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    stock_date = Column(Date, nullable=False)

    bundle_amount = Column(Float, nullable=True)   # cantidad de bultos
    bundle_size = Column(Float, nullable=True)     # tamaño del bulto
    bundle_unit = Column(Float, nullable=True)     # unidad de medida del bulto
    kilo_amount = Column(Float, nullable=True)     # cantidad en kilos
    unit_amount = Column(Float, nullable=True)     # cantidad en unidades

    # Relación con producto
    product_id = Column(Integer, ForeignKey("product.id"), nullable=False)
    product = relationship("ProductModel", back_populates="stocks")
