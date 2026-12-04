from flask import Blueprint, request, jsonify
from services.client.client_services import list_clients, get_client, create_client, update_client, delete_client
from utils import error_handler
from utils.error_handler import handle_api_errors
from utils.jwt_decorator import token_required

clients_bp = Blueprint("clients", __name__, url_prefix="/clients")

# EMPL y ADMIN pueden ver
@clients_bp.route("/", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def list_clients_route():
    return jsonify(list_clients())

@clients_bp.route("/<int:client_id>", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_client_route(client_id):
    return jsonify(get_client(client_id))

# Solo ADMIN puede crear
@clients_bp.route("/", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_client_route():
    data = request.get_json()
    return jsonify(create_client(data))

# Solo ADMIN puede actualizar
@clients_bp.route("/<int:client_id>", methods=["PUT"])
@token_required(roles=["ADMIN"])
@handle_api_errors
def update_client_route(client_id):
    data = request.get_json()
    return jsonify(update_client(client_id, data))

# Solo ADMIN puede eliminar
@clients_bp.route("/<int:client_id>", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_client_route(client_id):
    return jsonify(delete_client(client_id))