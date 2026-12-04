import bcrypt
from database.models.user.user_model import UserModel, UserRole
from domain.user.user_entity import UserEntity


class UserRepository:
    def __init__(self, db):
        self.db = db

    def create_user(self, user_entity: UserEntity):
        hashed_password = bcrypt.hashpw(
            user_entity.password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        user = UserModel(
            username=user_entity.username,
            email=user_entity.email,
            name=user_entity.name,
            phone_number=user_entity.phone_number,
            password=hashed_password,
            role=UserRole[user_entity.role],
            must_change_password=user_entity.must_change_password,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_user_by_id(self, user_id: int):
        return self.db.query(UserModel).filter(UserModel.id == user_id).first()

    def list_users(self):
        return self.db.query(UserModel).all()

    def get_user_by_username(self, username: str):
        return self.db.query(UserModel).filter(UserModel.username == username).first()

    def get_user_by_email(self, email: str):
        return self.db.query(UserModel).filter(UserModel.email == email).first()

    def update_user(self, user_id: int, data: dict):
        user = self.db.query(UserModel).filter(UserModel.id == user_id).first()
        if not user:
            return None

        for key, value in data.items():
            if key == "password":
                continue
            if key == "role" and isinstance(value, str):
                user.role = UserRole[value]
            elif hasattr(user, key):
                setattr(user, key, value)

        self.db.commit()
        self.db.refresh(user)
        return user

    def set_password(self, user_id: int, raw_password: str, must_change: bool = False):
        user = self.db.query(UserModel).filter(UserModel.id == user_id).first()
        if not user:
            return None

        hashed_password = bcrypt.hashpw(
            raw_password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        user.password = hashed_password
        user.must_change_password = must_change
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete_user(self, user_id: int):
        user = self.db.query(UserModel).filter(UserModel.id == user_id).first()
        if not user:
            return None
        self.db.delete(user)
        self.db.commit()
        return user
