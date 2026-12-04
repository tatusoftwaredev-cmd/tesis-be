from sqlalchemy import Column, Integer, Float, Date, Enum, ForeignKey
from sqlalchemy.orm import relationship
from database.db_manager import Base
import enum

class ShiftType(enum.Enum):
    MORNING = "MORNING"
    AFTERNOON = "AFTERNOON"
    SUNDAY = "SUNDAY"
    HOLIDAY = "HOLIDAY"

class RegisterModel(Base):
    __tablename__ = "register"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    register_date = Column(Date, nullable=False)
    shift = Column(Enum(ShiftType), nullable=False)
    total_income = Column(Float, default=0.0, nullable=False)
    total_outcome = Column(Float, default=0.0, nullable=False)

    monthly_record_id = Column(Integer, ForeignKey("monthly_record.id"), nullable=True)
    monthly_record = relationship("MonthlyRecordModel", back_populates="registers")

    # Relación 1:N con movimientos
    movements = relationship("MovementModel", back_populates="register")
