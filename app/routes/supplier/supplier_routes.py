from flask import Blueprint, request, jsonify
from services.supplier.supplier_services import create_supplier, get_supplier, list_suppliers, add_product_to_supplier, \
    remove_product_from_supplier, update_supplier, delete_supplier
from utils.jwt_decorator import token_required

suppliers_bp = Blueprint("suppliers", __name__, url_prefix="/suppliers")

@suppliers_bp.route("/", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_supplier_route():
    data = request.get_json()
    return jsonify(create_supplier(data))

@suppliers_bp.route("/", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def list_suppliers_route():
    return jsonify(list_suppliers())

@suppliers_bp.route("/<int:supplier_id>", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_supplier_route(supplier_id):
    return jsonify(get_supplier(supplier_id))

@suppliers_bp.route("/<int:supplier_id>/<int:product_id>/add", methods=["POST"])
@token_required(roles=["ADMIN"])
def add_product_to_supplier_route(supplier_id, product_id):
    return jsonify(add_product_to_supplier(supplier_id, product_id))

@suppliers_bp.route("/<int:supplier_id>", methods=["PUT"])
@token_required(roles=["ADMIN", "EMPL"])
def update_supplier_route(supplier_id):
    data = request.get_json()
    return jsonify(update_supplier(supplier_id, data))

@suppliers_bp.route("/<int:supplier_id>", methods=["DELETE"])
@token_required(roles=["ADMIN", "EMPL"])
def delete_supplier_route(supplier_id):
    return jsonify(delete_supplier(supplier_id))

@suppliers_bp.route("/<int:supplier_id>/<int:product_id>/remove", methods=["POST"])
@token_required(roles=["ADMIN", "EMPL"])
def remove_product_from_supplier_route(supplier_id, product_id):
    return jsonify(remove_product_from_supplier(supplier_id, product_id))
