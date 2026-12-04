from flask import Blueprint, request, jsonify
from services.register.register_services import create_register, get_register
from services.movement.movement_services import create_movement_for_register
from utils.jwt_decorator import token_required

registers_bp = Blueprint("registers", __name__, url_prefix="/registers")

@registers_bp.route("/", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_register_route():
    data = request.get_json()
    return jsonify(create_register(data))

@registers_bp.route("/<int:register_id>", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_register_route(register_id):
    return jsonify(get_register(register_id))

@registers_bp.route("/<int:register_id>/movements", methods=["POST"])
@token_required(roles=["ADMIN"])
def add_movement_to_register_route(register_id):
    data = request.get_json()
    return jsonify(create_movement_for_register(register_id, data))
