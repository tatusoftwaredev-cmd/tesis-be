from flask import Blueprint, request, jsonify
from services.invoice_account.invoice_account_services import create_invoice_account, get_invoice_account, update_invoice_account, delete_invoice_account, get_all_invoice_accounts
from services.open_account.open_account_services import create_open_account, get_open_account, update_open_account, delete_open_account, get_all_open_accounts
from utils.jwt_decorator import token_required
from utils.error_handler import handle_api_errors

client_accounts_bp = Blueprint("client_accounts", __name__, url_prefix="/clients")

# InvoiceAccount
@client_accounts_bp.route("/invoiceAccount", methods=["POST"])
@token_required(roles=["ADMIN"])
@handle_api_errors
def create_invoice_account_route():
    data = request.get_json()
    return jsonify(create_invoice_account(data))

@client_accounts_bp.route("/<int:client_id>/invoiceAccount", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_invoice_account_route(client_id):
    return jsonify(get_invoice_account(client_id))

@client_accounts_bp.route("/<int:client_id>/invoiceAccount", methods=["PUT"])
@token_required(roles=["ADMIN"])
@handle_api_errors
def update_invoice_account_route(client_id):
    data = request.get_json()
    return jsonify(update_invoice_account(client_id, data))

@client_accounts_bp.route("/<int:client_id>/invoiceAccount", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_invoice_account_route(client_id):
    return jsonify(delete_invoice_account(client_id))

@client_accounts_bp.route("/invoiceAccount", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_all_invoice_accounts_route():
    return jsonify(get_all_invoice_accounts())

# OpenAccount
@client_accounts_bp.route("/openAccount", methods=["POST"])
@token_required(roles=["ADMIN"])
@handle_api_errors
def create_open_account_route():
    data = request.get_json()
    return jsonify(create_open_account(data))

@client_accounts_bp.route("/<int:client_id>/openAccount", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_open_account_route(client_id):
    return jsonify(get_open_account(client_id))

@client_accounts_bp.route("/<int:client_id>/openAccount", methods=["PUT"])
@token_required(roles=["ADMIN"])
def update_open_account_route(client_id):
    data = request.get_json()
    return jsonify(update_open_account(client_id, data))

@client_accounts_bp.route("/openAccount", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_all_open_accounts_route():
    return jsonify(get_all_open_accounts())

@client_accounts_bp.route("/<int:client_id>/openAccount", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_open_account_route(client_id):
    return jsonify(delete_open_account(client_id))