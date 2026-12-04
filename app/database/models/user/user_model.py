from sqlalchemy import Column, Integer, String, Enum, Boolean
from database.db_manager import Base
import enum


class UserRole(enum.Enum):
    ADMIN = "ADMIN"
    EMPL = "EMPL"


class UserModel(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String, unique=True, nullable=True)
    email = Column(String, unique=True, nullable=True)
    name = Column(String, nullable=False)
    phone_number = Column(String, nullable=True)
    password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.EMPL)
    must_change_password = Column(Boolean, nullable=False, default=False)
