from sqlalchemy import Column, Integer, Float, Date
from sqlalchemy.orm import relationship
from database.db_manager import Base

class MonthlyRecordModel(Base):
    __tablename__ = "monthly_record"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    date = Column(Date, nullable=False)
    total_income = Column(Float, default=0.0, nullable=False)
    total_outcome = Column(Float, default=0.0, nullable=False)
    # Relación 1:N con registros
    registers = relationship("RegisterModel", back_populates="monthly_record")
