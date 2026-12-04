from flask import Blueprint, request, jsonify
from services.product.product_services import create_product, get_product, list_products, update_product, delete_product
from utils.jwt_decorator import token_required

products_bp = Blueprint("products", __name__, url_prefix="/products")

@products_bp.route("/", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def list_products_route():
    return jsonify(list_products())

@products_bp.route("/<int:product_id>", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_product_route(product_id):
    return jsonify(get_product(product_id))

@products_bp.route("/", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_product_route():
    data = request.get_json()
    return jsonify(create_product(data))

@products_bp.route("/<int:product_id>", methods=["PUT"])
@token_required(roles=["ADMIN"])
def update_product_route(product_id):
    data = request.get_json()
    return jsonify(update_product(product_id, data))

@products_bp.route("/<int:product_id>", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_product_route(product_id):
    return jsonify(delete_product(product_id))
