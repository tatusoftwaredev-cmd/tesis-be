from flask import Blueprint, request
from utils.jwt_decorator import token_required
from services.user.user_services import (
    create_user,
    get_user,
    list_users,
    update_user,
    delete_user,
    reset_user_password,
)

users_bp = Blueprint("user", __name__, url_prefix="/users")


@users_bp.route("/", methods=["POST", "OPTIONS"])
@token_required(roles=["ADMIN"])
def add_user():
    if request.method == "OPTIONS":
        return "", 200
    data = request.get_json()
    return create_user(data)


@users_bp.route("/<int:user_id>", methods=["GET"])
@token_required()
def get_user_route(user_id):
    return get_user(user_id)


@users_bp.route("/", methods=["GET", "OPTIONS"])
@token_required()
def list_users_route():
    if request.method == "OPTIONS":
        return "", 200
    return list_users()


@users_bp.route("/<int:user_id>", methods=["PUT", "OPTIONS"])
@token_required(roles=["ADMIN"])
def update_user_route(user_id):
    if request.method == "OPTIONS":
        return "", 200
    data = request.get_json()
    return update_user(user_id, data)


@users_bp.route("/<int:user_id>/reset-password", methods=["POST", "OPTIONS"])
@token_required(roles=["ADMIN"])
def reset_password_route(user_id):
    if request.method == "OPTIONS":
        return "", 200
    return reset_user_password(user_id)


@users_bp.route("/<int:user_id>", methods=["DELETE", "OPTIONS"])
@token_required(roles=["ADMIN"])
def delete_user_route(user_id):
    if request.method == "OPTIONS":
        return "", 200
    return delete_user(user_id)

