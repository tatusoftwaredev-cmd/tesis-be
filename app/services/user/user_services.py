import secrets
import string
from flask import make_response, jsonify
from repositories.user.user_repository import UserRepository
from domain.user.user_entity import UserEntity
from database.db_manager import SessionLocal
from utils.email_services import send_temp_password_email


def _generate_temp_password(length: int = 8) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def _serialize_user(user):
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "name": user.name,
        "phone_number": user.phone_number,
        "role": user.role.value,
        "must_change_password": bool(user.must_change_password),
    }


def create_user(data):
    with SessionLocal() as db:
        repo = UserRepository(db)
        role = data["role"]

        if role == "EMPL":
            if repo.get_user_by_username(data["username"]):
                return make_response(jsonify({"error": "El nombre de usuario ya existe"}), 400)
            user_entity = UserEntity(
                username=data["username"],
                email=None,
                name=data["name"],
                phone_number=data.get("phone_number"),
                password=data["password"],
                role="EMPL",
            )
        elif role == "ADMIN":
            if repo.get_user_by_email(data["email"]):
                return make_response(jsonify({"error": "El correo electrónico ya existe"}), 400)
            user_entity = UserEntity(
                username=None,
                email=data["email"],
                name=data["name"],
                phone_number=data.get("phone_number"),
                password=data["password"],
                role="ADMIN",
            )
        else:
            return make_response(jsonify({"error": "Rol inválido"}), 400)

        user = repo.create_user(user_entity)
        return make_response(jsonify(_serialize_user(user)), 200)


def get_user(user_id):
    with SessionLocal() as db:
        repo = UserRepository(db)
        user = repo.get_user_by_id(user_id)
        if user:
            return make_response(jsonify(_serialize_user(user)), 200)
        return make_response(jsonify({"error": "Usuario no encontrado"}), 404)


def list_users():
    with SessionLocal() as db:
        repo = UserRepository(db)
        users = repo.list_users()
        return make_response(jsonify([_serialize_user(u) for u in users]), 200)


def update_user(user_id, data):
    with SessionLocal() as db:
        repo = UserRepository(db)
        existing = repo.get_user_by_id(user_id)
        if not existing:
            return make_response(jsonify({"error": "Usuario no encontrado"}), 404)

        new_role = data.get("role", existing.role.value)
        clean_data = {
            "name": data.get("name", existing.name),
            "phone_number": data.get("phone_number", existing.phone_number),
            "role": new_role,
        }

        if new_role == "ADMIN":
            clean_data["email"] = data.get("email")
            clean_data["username"] = None
        else:
            clean_data["username"] = data.get("username")
            clean_data["email"] = None

        user = repo.update_user(user_id, clean_data)
        return make_response(jsonify(_serialize_user(user)), 200)


def reset_user_password(user_id):
    with SessionLocal() as db:
        repo = UserRepository(db)
        user = repo.get_user_by_id(user_id)
        if not user:
            return make_response(jsonify({"error": "Usuario no encontrado"}), 404)

        temp_password = _generate_temp_password(8)

        if user.role.value == "ADMIN":
            if not user.email:
                return make_response(
                    jsonify({"error": "El administrador no tiene un correo electrónico configurado"}),
                    400,
                )
            try:
                send_temp_password_email(user.email, user.name, temp_password)
            except Exception as e:
                return make_response(
                    jsonify({"error": f"No se pudo enviar el correo: {str(e)}"}),
                    500,
                )

            repo.set_password(user.id, temp_password, must_change=True)
            return make_response(
                jsonify({
                    "role": "ADMIN",
                    "message": f"Se envió una contraseña temporal al correo {user.email}.",
                }),
                200,
            )

        repo.set_password(user.id, temp_password, must_change=True)
        return make_response(
            jsonify({
                "role": "EMPL",
                "message": "Contraseña reiniciada correctamente.",
                "temporary_password": temp_password,
            }),
            200,
        )


def delete_user(user_id):
    with SessionLocal() as db:
        repo = UserRepository(db)
        user = repo.delete_user(user_id)
        if not user:
            return make_response(jsonify({"error": "Usuario no encontrado"}), 404)

        return make_response(
            jsonify({"message": f"Usuario con id {user_id} eliminado correctamente"}),
            200,
        )

