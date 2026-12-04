from sqlalchemy import Column, Integer, String, Text, Float
from sqlalchemy.orm import relationship
from database.db_manager import Base

class GroupModel(Base):
    __tablename__ = "group"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    group_code = Column(String, index=True, unique=True, nullable=False)
    group_name = Column(String, unique=True, nullable=False)
    group_description = Column(Text, nullable=True)
    max_coverage_days = Column(Float, default=5.0, nullable=False)

    # Relación 1:N con productos
    products = relationship("ProductModel", back_populates="group")
