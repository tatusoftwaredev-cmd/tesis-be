import jwt
from flask import Blueprint, request, jsonify, make_response


from utils.jwt_decorator import token_required
from services.auth.auth_services import login, change_password, SECRET_KEY, update_own_profile

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["POST", "OPTIONS"])
def login_route():
    if request.method == "OPTIONS":
        return "", 200
    data = request.get_json()
    return login(data)


@auth_bp.route("/change-password", methods=["POST", "OPTIONS"])
@token_required()
def change_password_route(*args, **kwargs):
    if request.method == "OPTIONS":
        return "", 200

    auth_header = request.headers.get("Authorization", "")
    token = auth_header.replace("Bearer ", "").strip()
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = decoded.get("user_id")
    except Exception:
        return make_response(jsonify({"error": "Token inválido o expirado"}), 401)

    data = request.get_json()
    return change_password(user_id, data)

@auth_bp.route("/profile", methods=["PUT", "OPTIONS"])
@token_required()
def update_profile_route(*args, **kwargs):
    if request.method == "OPTIONS":
        return "", 200

    auth_header = request.headers.get("Authorization", "")
    token = auth_header.replace("Bearer ", "").strip()
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = decoded.get("user_id")
    except Exception:
        return make_response(jsonify({"error": "Token inválido o expirado"}), 401)

    data = request.get_json()
    return update_own_profile(user_id, data)