from flask import Blueprint, request, jsonify
from services.monthly_record.monthly_record_services import (
    create_monthly_record_service,
    get_all_monthly_records_service,
    create_register_service,
    search_monthly_record_by_date, delete_monthly_record_service, delete_register_service
)
from utils.jwt_decorator import token_required

accounting_bp = Blueprint("accounting", __name__, url_prefix="/accounting")

# --- Rutas de Meses (Monthly Records) ---

@accounting_bp.route("/monthly-records", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_monthly_record_route():
    data = request.get_json()
    result, status_code = create_monthly_record_service(data)
    return jsonify(result), status_code

@accounting_bp.route("/monthly-records", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_all_monthly_records_route():
    result, status_code = get_all_monthly_records_service()
    return jsonify(result), status_code

# --- Rutas de Cajas Diarias / Turnos (Registers) ---

@accounting_bp.route("/registers", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_register_route():
    data = request.get_json()
    result, status_code = create_register_service(data)
    return jsonify(result), status_code


@accounting_bp.route("/monthly-records/search", methods=["GET"])
@token_required(roles=["ADMIN"])
def search_monthly_record_route():
    year_month = request.args.get("date")
    if not year_month:
        return jsonify({"error": "Debe especificar el parámetro date (YYYY-MM)"}), 400

    result, status_code = search_monthly_record_by_date(year_month)
    return jsonify(result), status_code


@accounting_bp.route("/monthly-records/<int:monthly_id>", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_monthly_record_route(monthly_id):
    result, status_code = delete_monthly_record_service(monthly_id)
    return jsonify(result), status_code


@accounting_bp.route("/registers/<int:register_id>", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_register_route(register_id):
    result, status_code = delete_register_service(register_id)
    return jsonify(result), status_code
