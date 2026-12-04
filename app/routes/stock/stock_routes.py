from flask import Blueprint, request, jsonify
from services.stock.stock_services import (create_stock, get_stock, list_stock_by_product, list_stock_by_date,
                                           update_stock, delete_stock)
from utils.jwt_decorator import token_required

stocks_bp = Blueprint("stocks", __name__, url_prefix="/stocks")

@stocks_bp.route("/", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_stock_route():
    data = request.get_json()
    return jsonify(create_stock(data))

@stocks_bp.route("/<int:stock_id>", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_stock_route(stock_id):
    return jsonify(get_stock(stock_id))

@stocks_bp.route("/product/<int:product_id>", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def list_stock_by_product_route(product_id):
    return jsonify(list_stock_by_product(product_id))

@stocks_bp.route("/date/<string:stock_date>", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def list_stock_by_date_route(stock_date):
    return jsonify(list_stock_by_date(stock_date))

@stocks_bp.route("/<int:stock_id>", methods=["PUT"])
@token_required(roles=["ADMIN"])
def update_stock_route(stock_id):
    data = request.get_json()
    return jsonify(update_stock(stock_id, data))

@stocks_bp.route("/<int:stock_id>", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_stock_route(stock_id):
    return jsonify(delete_stock(stock_id))

