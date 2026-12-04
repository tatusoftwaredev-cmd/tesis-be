from flask import Blueprint, request, jsonify
from services.movement.movement_services import create_movement, delete_movement, update_movement_for_register
from services.bill.bill_services import liquidate_invoice_account  # 🌟 Importamos el nuevo servicio
from utils.jwt_decorator import token_required

movements_bp = Blueprint("movements", __name__, url_prefix="/accounts")

# Crear movimiento en una cuenta
@movements_bp.route("/openAccount/<int:account_id>/movements", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_open_movement(account_id):
    print("AccountId: ", account_id)
    data = request.get_json()
    return jsonify(create_movement("open", account_id, data))

@movements_bp.route("/invoiceAccount/<int:account_id>/movements", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_invoice_movement(account_id):
    data = request.get_json()
    return jsonify(create_movement("invoice", account_id, data))

@movements_bp.route("/register/<int:register_id>/movements", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_register_movement(register_id):
    data = request.get_json()
    return jsonify(create_movement("register", register_id, data))

# # Listar movimientos
# @movements_bp.route("/openAccount/<int:account_id>/movements", methods=["GET"])
# @token_required(roles=["ADMIN", "EMPL"])
# def list_open_movements(account_id):
#     return jsonify(list_movements("open", account_id))
#
# @movements_bp.route("/invoiceAccount/<int:account_id>/movements", methods=["GET"])
# @token_required(roles=["ADMIN", "EMPL"])
# def list_invoice_movements(account_id):
#     return jsonify(list_movements("invoice", account_id))

# Eliminar movimiento
@movements_bp.route("/movements/<int:movement_id>", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_movement_route(movement_id):
    result, status_code = delete_movement(movement_id)
    return jsonify(result), status_code

# Editar movimiento de registro
@movements_bp.route("/movements/<int:movement_id>", methods=["PUT"])
@token_required(roles=["ADMIN"])
def update_movement_route(movement_id):
    data = request.get_json()
    result, status_code = update_movement_for_register(movement_id, data)
    return jsonify(result), status_code

# 🌟 NUEVO: Liquidar y cerrar facturación del periodo actual
@movements_bp.route("/invoiceAccount/<int:account_id>/liquidate", methods=["POST"])
@token_required(roles=["ADMIN"])
def liquidate_invoice_movement(account_id):
    result, status_code = liquidate_invoice_account(account_id)
    return jsonify(result), status_code
