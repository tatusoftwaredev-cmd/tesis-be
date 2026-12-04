import os
from dotenv import load_dotenv
from database.db_manager import SessionLocal
from repositories.user.user_repository import UserRepository
from domain.user.user_entity import UserEntity

load_dotenv()


def create_initial_admin():
    admin_email = os.getenv("INITIAL_ADMIN_EMAIL", "admin@sistema.com")
    admin_password = os.getenv("INITIAL_ADMIN_PASSWORD", "Admin1234")
    admin_name = os.getenv("INITIAL_ADMIN_NAME", "Administrador Principal")

    with SessionLocal() as db:
        repo = UserRepository(db)
        existing = repo.get_user_by_email(admin_email)
        if existing:
            print(f"El administrador {admin_email} ya existe.")
            return

        admin_entity = UserEntity(
            name=admin_name,
            email=admin_email,
            phone_number="0000000000",
            password=admin_password,
            role="ADMIN",
            must_change_password=False,
        )
        repo.create_user(admin_entity)
        print(f"Administrador inicial creado con éxito: {admin_email}")


if __name__ == "__main__":
    create_initial_admin()
