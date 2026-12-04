from flask import Blueprint, request, jsonify

from database.db_manager import SessionLocal
from database.models.order.order_model import OrderModel, OrderStatus
from utils.jwt_decorator import token_required
from services.order.order_services import (
    list_orders,
    create_order,
    update_order,
    delete_order,
    mark_order_as_received,
    mark_orders_batch_as_received
)
from tf_model.model_trainer import train_order_model
from services.order.order_ia_services import generate_order_suggestions

orders_bp = Blueprint("orders", __name__, url_prefix="/orders")

# ==========================================
# RUTAS CRUD DE PEDIDOS
# ==========================================

# Listar todos los pedidos (permite filtrar con ?status=PENDIENTE)
@orders_bp.route("", methods=["GET"])
@token_required(roles=["ADMIN", "EMPL"])
def get_orders_route():
    status_filter = request.args.get("status")
    result, status_code = list_orders(status_filter)
    return jsonify(result), status_code

# Crear un nuevo pedido manual (o confirmar sugerencia de IA)
@orders_bp.route("", methods=["POST"])
@token_required(roles=["ADMIN"])
def create_order_route():
    data = request.get_json()
    result, status_code = create_order(data)
    return jsonify(result), status_code

# Eliminar un pedido
@orders_bp.route("/<int:order_id>", methods=["DELETE"])
@token_required(roles=["ADMIN"])
def delete_order_route(order_id):
    result, status_code = delete_order(order_id)
    return jsonify(result), status_code


# ==========================================
# RUTAS DE INTELIGENCIA ARTIFICIAL (PREDICCIÓN)
# ==========================================

# Entrenar o re-entrenar la red neuronal con datos reales y sintéticos
@orders_bp.route("/ai/train", methods=["POST"])
@token_required(roles=["ADMIN"])
def train_ai_orders_route():
    data = request.get_json(silent=True) or {}
    epochs = int(data.get("epochs", 60))
    result, status_code = train_order_model(epochs=epochs)
    return jsonify(result), status_code

def _parse_int_list(raw_value: str | None) -> list[int]:
    if not raw_value:
        return []
    result = []
    for part in raw_value.split(","):
        part = part.strip()
        if part.isdigit():
            result.append(int(part))
    return result

@orders_bp.route("/ai/suggestions", methods=["GET"])
@token_required(roles=["ADMIN"])
def get_ai_order_suggestions_route():
    target_date = request.args.get("date")
    coverage_days = request.args.get("coverage_days", type=float)

    # Soporta tanto ?supplier_ids=1,2 como ?supplier_id=1
    supplier_ids = _parse_int_list(request.args.get("supplier_ids"))
    single_sup = request.args.get("supplier_id", type=int)
    if single_sup and single_sup not in supplier_ids:
        supplier_ids.append(single_sup)

    # Soporta tanto ?group_ids=2,3 como ?group_id=2
    group_ids = _parse_int_list(request.args.get("group_ids"))
    single_grp = request.args.get("group_id", type=int)
    if single_grp and single_grp not in group_ids:
        group_ids.append(single_grp)

    result, status_code = generate_order_suggestions(
        target_date_str=target_date,
        supplier_ids=supplier_ids or None,
        group_ids=group_ids or None,
        coverage_days=coverage_days,
    )
    return jsonify(result), status_code

@orders_bp.route("/<int:order_id>/receive", methods=["PATCH"])
@token_required(roles=["ADMIN", "EMPL"])
def receive_single_order_route(order_id: int):
    data = request.get_json(silent=True) or {}
    result, status_code = mark_order_as_received(order_id, data)
    return jsonify(result), status_code


@orders_bp.route("/receive-batch", methods=["PATCH"])
@token_required(roles=["ADMIN", "EMPL"])
def receive_batch_orders_route():
    data = request.get_json(silent=True) or {}
    order_ids = data.get("order_ids", [])
    result, status_code = mark_orders_batch_as_received(order_ids)
    return jsonify(result), status_code

# Editar cantidades o estado (usa tu servicio update_order que ya marca was_corrected=True)
@orders_bp.route("/<int:order_id>", methods=["PUT", "PATCH"])
@token_required(roles=["ADMIN"])
def update_order_route(order_id):
    data = request.get_json() or {}
    result, status_code = update_order(order_id, data)
    return jsonify(result), status_code


# Cancelar un pedido individual
@orders_bp.route("/<int:order_id>/cancel", methods=["PATCH"])
@token_required(roles=["ADMIN"])
def cancel_order_route(order_id: int):
    with SessionLocal() as db:
        order = db.query(OrderModel).filter_by(id=order_id).first()
        if not order:
            return jsonify({"error": "Pedido no encontrado."}), 404
        if order.status != OrderStatus.PENDING:
            return jsonify({"error": "Solo se pueden cancelar pedidos pendientes."}), 400
        order.status = OrderStatus.CANCELED
        db.commit()
    return jsonify({"message": "Pedido cancelado.", "order_id": order_id}), 200


@orders_bp.route("/cancel-batch", methods=["POST"])
@token_required(roles=["ADMIN"])
def cancel_orders_batch_route():
    data = request.get_json() or {}
    order_ids = data.get("order_ids", [])
    if not order_ids:
        return jsonify({"error": "Debes enviar una lista 'order_ids'."}), 400

    canceled = 0
    with SessionLocal() as db:
        orders = db.query(OrderModel).filter(OrderModel.id.in_(order_ids)).all()
        for order in orders:
            if order.status == OrderStatus.PENDING:
                order.status = OrderStatus.CANCELED
                canceled += 1
        db.commit()

    return jsonify({"message": f"{canceled} pedidos cancelados.", "canceled_count": canceled}), 200