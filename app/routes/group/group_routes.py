from flask import Blueprint, request, jsonify
from services.group.group_services import create_group, get_group, list_groups, update_group, delete_group
from utils.jwt_decorator import token_required

groups_bp = Blueprint("groups", __name__, url_prefix="/groups")

@groups_bp.route("/", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def list_groups_route():
    return jsonify(list_groups())

@groups_bp.route("/<int:group_id>", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_group_route(group_id):
    return jsonify(get_group(group_id))

@groups_bp.route("/", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_group_route():
    data = request.get_json()
    return jsonify(create_group(data))

@groups_bp.route("/<int:group_id>", methods=["PUT"])
@token_required(roles=["ADMIN"])
def update_group_route(group_id):
    data = request.get_json()
    return jsonify(update_group(group_id, data))

@groups_bp.route("/<int:group_id>", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_group_route(group_id):
    return jsonify(delete_group(group_id))
