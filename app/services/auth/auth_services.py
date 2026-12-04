import bcrypt
import jwt
import datetime
from database.db_manager import SessionLocal
from repositories.user.user_repository import UserRepository
from flask import make_response, jsonify

SECRET_KEY = "mi_clave_super_secreta"


def login(data):
    with SessionLocal() as db:
        repo = UserRepository(db)
        role = data.get("role")
        password = data.get("password", "")

        user = None
        if role == "EMPL":
            username = data.get("username")
            user = repo.get_user_by_username(username)
        elif role == "ADMIN":
            email = data.get("email")
            user = repo.get_user_by_email(email)

        if not user:
            return make_response(jsonify({"error": "Usuario o contraseña incorrectos"}), 401)

        if not bcrypt.checkpw(password.encode("utf-8"), user.password.encode("utf-8")):
            return make_response(jsonify({"error": "Usuario o contraseña incorrectos"}), 401)

        payload = {
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
            "name": user.name,
            "role": user.role.value,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=60),
            "iat": datetime.datetime.utcnow(),
        }

        token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
        body = {
            "token": token,
            "user": {
                "id": user.id,
                "name": user.name,
                "username": user.username,
                "email": user.email,
                "phone_number": user.phone_number,
                "role": user.role.value,
                "must_change_password": bool(user.must_change_password),
            },
        }
        return make_response(jsonify(body), 200)


def change_password(user_id, data):
    current_password = data.get("current_password", "")
    new_password = data.get("new_password", "")

    if not new_password or len(new_password) < 6:
        return make_response(
            jsonify({"error": "La nueva contraseña debe tener al menos 6 caracteres"}),
            400,
        )

    with SessionLocal() as db:
        repo = UserRepository(db)
        user = repo.get_user_by_id(user_id)
        if not user:
            return make_response(jsonify({"error": "Usuario no encontrado"}), 404)

        if not bcrypt.checkpw(current_password.encode("utf-8"), user.password.encode("utf-8")):
            return make_response(
                jsonify({"error": "La contraseña actual o temporal es incorrecta"}),
                401,
            )

        updated_user = repo.set_password(user.id, new_password, must_change=False)
        body = {
            "message": "Contraseña actualizada correctamente",
            "user": {
                "id": updated_user.id,
                "name": updated_user.name,
                "username": updated_user.username,
                "email": updated_user.email,
                "phone_number": updated_user.phone_number,
                "role": updated_user.role.value,
                "must_change_password": False,
            },
        }
        return make_response(jsonify(body), 200)

def update_own_profile(user_id, data):
    with SessionLocal() as db:
        repo = UserRepository(db)
        user = repo.get_user_by_id(user_id)
        if not user:
            return make_response(jsonify({"error": "Usuario no encontrado"}), 404)

        name = (data.get("name") or "").strip()
        phone_number = (data.get("phone_number") or "").strip()

        if not name:
            return make_response(jsonify({"error": "El nombre es obligatorio"}), 400)

        clean_data = {
            "name": name,
            "phone_number": phone_number,
        }

        if user.role.value == "ADMIN":
            email = (data.get("email") or "").strip()
            if not email:
                return make_response(jsonify({"error": "El correo es obligatorio"}), 400)
            existing = repo.get_user_by_email(email)
            if existing and existing.id != user.id:
                return make_response(jsonify({"error": "Ese correo ya está en uso"}), 400)
            clean_data["email"] = email
        else:
            username = (data.get("username") or "").strip()
            if not username:
                return make_response(jsonify({"error": "El nombre de usuario es obligatorio"}), 400)
            existing = repo.get_user_by_username(username)
            if existing and existing.id != user.id:
                return make_response(jsonify({"error": "Ese nombre de usuario ya está en uso"}), 400)
            clean_data["username"] = username

        updated = repo.update_user(user.id, clean_data)
        body = {
            "message": "Perfil actualizado correctamente",
            "user": {
                "id": updated.id,
                "name": updated.name,
                "username": updated.username,
                "email": updated.email,
                "phone_number": updated.phone_number,
                "role": updated.role.value,
                "must_change_password": bool(updated.must_change_password),
            },
        }
        return make_response(jsonify(body), 200)