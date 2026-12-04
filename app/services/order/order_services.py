from datetime import datetime, date
from database.db_manager import SessionLocal
from database.models.order.order_model import OrderModel, OrderStatus
from database.models.product.product_model import ProductModel
from database.models.stock.stock_model import StockModel


def _serialize_order(order: OrderModel) -> dict:
    """Convierte una instancia de OrderModel en diccionario serializable para JSON."""
    return {
        "id": order.id,
        "product_id": order.product_id,
        "product_name": order.product.product_name if order.product else None,
        "product_code": order.product.code if order.product else None,
        "format": order.product.format.value if order.product and hasattr(order.product.format, "value") else None,
        "group_name": order.product.group.group_name if order.product and order.product.group else None,
        "group_id": order.product.group.id if order.product and order.product.group else None,
        "supplier_id": order.supplier_id,
        "supplier_name": order.supplier.supplier_name if order.supplier else None,
        "order_date": str(order.order_date),
        "status": order.status.value if hasattr(order.status, "value") else str(order.status),
        "unit_amount": order.unit_amount,
        "kilo_amount": order.kilo_amount,
        "bundle_amount": order.bundle_amount,
        "bundle_unit": order.bundle_unit,
        "bundle_size": order.bundle_size,
        "was_corrected": order.was_corrected,
    }


def list_orders(status_filter: str = None):
    """Lista todos los pedidos, filtrando por estado si se indica."""
    with SessionLocal() as db:
        query = db.query(OrderModel)

        if status_filter:
            try:
                status_enum = OrderStatus(status_filter.upper())
                query = query.filter(OrderModel.status == status_enum)
            except ValueError:
                return {"error": f"Estado inválido: {status_filter}"}, 400

        orders = query.order_by(OrderModel.id.desc()).all()
        return [_serialize_order(o) for o in orders], 200



def create_order(data: dict):
    """Crea un pedido manual o confirma una sugerencia generada por la IA."""
    if not data or "product_id" not in data:
        return {"error": "Falta el campo obligatorio 'product_id'."}, 400

    with SessionLocal() as db:
        product = db.query(ProductModel).filter_by(id=data["product_id"]).first()
        if not product:
            return {"error": "Producto no encontrado."}, 404

        order_date = (
            datetime.strptime(data["order_date"], "%Y-%m-%d").date()
            if data.get("order_date")
            else date.today()
        )

        status_str = data.get("status", "PENDIENTE").upper()
        try:
            status_enum = OrderStatus(status_str)
        except ValueError:
            return {"error": f"Estado inválido: {status_str}"}, 400

        new_order = OrderModel(
            product_id=data["product_id"],
            supplier_id=data.get("supplier_id"),
            order_date=order_date,
            status=status_enum,
            unit_amount=data.get("unit_amount"),
            kilo_amount=data.get("kilo_amount"),
            bundle_amount=data.get("bundle_amount"),
            bundle_unit=data.get("bundle_unit"),
            bundle_size=data.get("bundle_size"),
            was_corrected=bool(data.get("was_corrected", False)),
        )

        db.add(new_order)
        db.commit()
        db.refresh(new_order)

        return _serialize_order(new_order), 201


def update_order(order_id: int, data: dict):
    """Actualiza cantidades o estado de un pedido existente."""
    with SessionLocal() as db:
        order = db.query(OrderModel).filter_by(id=order_id).first()
        if not order:
            return {"error": "Pedido no encontrado."}, 404

        if "status" in data:
            try:
                order.status = OrderStatus(data["status"].upper())
            except ValueError:
                return {"error": f"Estado inválido: {data['status']}"}, 400

        if "supplier_id" in data:
            order.supplier_id = data["supplier_id"]

        if "order_date" in data and data["order_date"]:
            order.order_date = datetime.strptime(data["order_date"], "%Y-%m-%d").date()

        # Si se modifican cantidades después de creado, marcamos como corregido
        quantity_fields = ("unit_amount", "kilo_amount", "bundle_amount", "bundle_unit", "bundle_size")
        quantity_changed = False
        for field in quantity_fields:
            if field in data:
                setattr(order, field, data[field])
                quantity_changed = True

        if "was_corrected" in data:
            order.was_corrected = bool(data["was_corrected"])
        elif quantity_changed:
            order.was_corrected = True

        db.commit()
        db.refresh(order)

        return _serialize_order(order), 200


def delete_order(order_id: int):
    """Elimina un pedido por su ID."""
    with SessionLocal() as db:
        order = db.query(OrderModel).filter_by(id=order_id).first()
        if not order:
            return {"error": "Pedido no encontrado."}, 404

        db.delete(order)
        db.commit()

        return {"message": "Pedido eliminado correctamente."}, 200


def _process_order_reception(db, order: OrderModel, received_data: dict, reception_date: date):
    """Lógica interna que marca una orden como RECEIVED y suma el ingreso a StockModel."""
    quantity_fields = ("unit_amount", "kilo_amount", "bundle_amount")
    for field in quantity_fields:
        if field in received_data and received_data[field] is not None:
            new_val = float(received_data[field])
            if getattr(order, field) != new_val:
                setattr(order, field, new_val)
                order.was_corrected = True

    order.status = OrderStatus.RECEIVED

    # Obtenemos el último conteo/saldo registrado para este producto
    latest_stock = (
        db.query(StockModel)
        .filter(StockModel.product_id == order.product_id)
        .order_by(StockModel.stock_date.desc(), StockModel.id.desc())
        .first()
    )

    prev_unit = (latest_stock.unit_amount or 0.0) if latest_stock else 0.0
    prev_kilo = (latest_stock.kilo_amount or 0.0) if latest_stock else 0.0
    prev_bundle = (latest_stock.bundle_amount or 0.0) if latest_stock else 0.0

    new_stock = StockModel(
        stock_date=reception_date,
        product_id=order.product_id,
        unit_amount=(
            (prev_unit + order.unit_amount)
            if order.unit_amount is not None
            else (latest_stock.unit_amount if latest_stock else None)
        ),
        kilo_amount=(
            (prev_kilo + order.kilo_amount)
            if order.kilo_amount is not None
            else (latest_stock.kilo_amount if latest_stock else None)
        ),
        bundle_amount=(
            (prev_bundle + order.bundle_amount)
            if order.bundle_amount is not None
            else (latest_stock.bundle_amount if latest_stock else None)
        ),
        bundle_unit=order.bundle_unit or (latest_stock.bundle_unit if latest_stock else None),
        bundle_size=order.bundle_size or (latest_stock.bundle_size if latest_stock else None),
    )
    db.add(new_stock)


def mark_order_as_received(order_id: int, received_data: dict = None):
    """Marca un pedido individual como RECEIVED y suma la mercadería al stock."""
    received_data = received_data or {}
    reception_date = date.today()

    with SessionLocal() as db:
        order = db.query(OrderModel).filter_by(id=order_id).first()
        if not order:
            return {"error": "Pedido no encontrado."}, 404
        if order.status == OrderStatus.RECEIVED:
            return {"error": "Este pedido ya fue marcado como recibido."}, 400
        if order.status == OrderStatus.CANCELED:
            return {"error": "No se puede recibir un pedido cancelado."}, 400

        _process_order_reception(db, order, received_data, reception_date)
        db.commit()

        return {
            "message": "Pedido marcado como recibido y sumado al stock.",
            "order_id": order.id,
            "status": order.status.value,
            "was_corrected": order.was_corrected,
        }, 200


def mark_orders_batch_as_received(order_ids: list[int]):
    """Marca múltiples pedidos pendientes como RECEIVED en una sola transacción."""
    if not order_ids:
        return {"error": "Debe enviar al menos un ID de pedido."}, 400

    reception_date = date.today()
    with SessionLocal() as db:
        orders = (
            db.query(OrderModel)
            .filter(OrderModel.id.in_(order_ids), OrderModel.status == OrderStatus.PENDING)
            .all()
        )
        if not orders:
            return {"error": "No se encontraron pedidos pendientes válidos para recibir."}, 404

        processed_ids = []
        for order in orders:
            _process_order_reception(db, order, {}, reception_date)
            processed_ids.append(order.id)

        db.commit()

        return {
            "message": f"{len(processed_ids)} pedidos recibidos y sumados al stock correctamente.",
            "received_order_ids": processed_ids,
        }, 200