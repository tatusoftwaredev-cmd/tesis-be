import math
from datetime import date, datetime
from database.db_manager import SessionLocal
from database.models.product.product_model import ProductModel
from database.models.stock.stock_model import StockModel
from database.models.order.order_model import OrderModel
from database.models.supplier.supplier_model import SupplierModel
from tf_model.model_instance import model_manager
from tf_model.data_processor import (
    process_features_for_product,
    get_weather_features,
    get_calendar_features,
    get_stock_metrics,
)
from tf_model.model_trainer import train_order_model


def _get_bundle_reference(db, product_id: int) -> tuple[float, float]:
    """Busca el tamaño de bulto (unidades o kilos por bulto) desde el último stock o pedido del producto."""
    last_stock = (
        db.query(StockModel)
        .filter_by(product_id=product_id)
        .order_by(StockModel.stock_date.desc(), StockModel.id.desc())
        .first()
    )
    if last_stock:
        units_per_bundle = float(last_stock.bundle_unit or 0.0)
        kilos_per_bundle = float(last_stock.bundle_size or 0.0)
        if units_per_bundle > 0 or kilos_per_bundle > 0:
            return units_per_bundle, kilos_per_bundle

    last_order = (
        db.query(OrderModel)
        .filter_by(product_id=product_id)
        .order_by(OrderModel.order_date.desc(), OrderModel.id.desc())
        .first()
    )
    if last_order:
        units_per_bundle = float(last_order.bundle_unit or 0.0)
        kilos_per_bundle = float(last_order.bundle_size or 0.0)
        if units_per_bundle > 0 or kilos_per_bundle > 0:
            return units_per_bundle, kilos_per_bundle

    return 1.0, 1.0


def denormalize_prediction(db, product: ProductModel, raw_qty: float) -> dict:
    """
    Convierte la cantidad neta predicha por la red neuronal al formato exacto
    que espera OrderModel (UNITS, KILOS, BUNDLE_UNITS, BUNDLE_KILOS).
    """
    fmt = product.format.value if hasattr(product.format, "value") else str(product.format)
    clean_qty = max(0.0, float(raw_qty))

    result = {
        "format": fmt,
        "unit_amount": None,
        "kilo_amount": None,
        "bundle_amount": None,
        "bundle_unit": None,
        "bundle_size": None,
    }

    if clean_qty <= 0.1:
        return result

    if fmt == "UNITS":
        result["unit_amount"] = int(math.ceil(clean_qty))
    elif fmt == "KILOS":
        result["kilo_amount"] = round(clean_qty, 2)
    elif fmt == "BUNDLE_UNITS":
        units_per_bundle, _ = _get_bundle_reference(db, product.id)
        bundles = int(math.ceil(clean_qty / max(1.0, units_per_bundle)))
        result["bundle_amount"] = bundles
        result["bundle_unit"] = int(units_per_bundle)
    elif fmt == "BUNDLE_KILOS":
        _, kilos_per_bundle = _get_bundle_reference(db, product.id)
        bundles = int(math.ceil(clean_qty / max(0.1, kilos_per_bundle)))
        result["bundle_amount"] = bundles
        result["bundle_size"] = round(kilos_per_bundle, 2)

    return result


def generate_order_suggestions(
    target_date_str: str = None,
    supplier_ids: list[int] = None,
    group_ids: list[int] = None,
    coverage_days: float = None,
):
    target_date = (
        datetime.strptime(target_date_str, "%Y-%m-%d").date()
        if target_date_str
        else date.today()
    )

    if not model_manager.is_trained:
        if not model_manager.load():
            _, status = train_order_model()
            if status != 200 or not model_manager.load():
                return {"error": "No se pudo inicializar ni entrenar el modelo de IA."}, 500

    with SessionLocal() as db:
        query = db.query(ProductModel)

        if group_ids:
            query = query.filter(ProductModel.group_id.in_(group_ids))
        if supplier_ids:
            if supplier_ids:
                query = query.filter(
                    ProductModel.suppliers.any(SupplierModel.id.in_(supplier_ids))
                )

        products = query.all()
        if not products:
            return {"suggestions": [], "message": "No se encontraron productos para los filtros aplicados."}, 200

        # Consultamos el clima de Chaco una sola vez para toda la tanda
        weather_today = get_weather_features(target_date)
        calendar_today = get_calendar_features(target_date)

        features_batch = []
        for p in products:
            vec = process_features_for_product(db, p, target_date, weather_cache=weather_today)
            features_batch.append(vec)

        raw_predictions = model_manager.predict(features_batch)

        suggestions = []
        for product, raw_pred in zip(products, raw_predictions):
            formatted_qty = denormalize_prediction(db, product, raw_pred)
            stock_info = get_stock_metrics(db, product, target_date)

            # Prioridad: 1) Parámetro manual (?coverage_days=), 2) Configuración del grupo en BD, 3) 5.0 días
            if coverage_days is not None and coverage_days > 0:
                effective_max_days = float(coverage_days)
            elif product.group and product.group.max_coverage_days is not None:
                effective_max_days = float(product.group.max_coverage_days)
            else:
                effective_max_days = 5.0

            # Usamos el mayor entre el consumo diario medido y el pedido habitual para no subestimar pedidos diarios
            reference_daily_demand = max(
                0.5,
                float(stock_info["daily_consumption_rate"]),
                float(stock_info["avg_order_qty"]),
            )
            current_stock = max(0.0, float(stock_info["current_stock"]))
            max_allowed_qty = max(0.0, (reference_daily_demand * effective_max_days) - current_stock)

            adjusted_pred = min(float(raw_pred), max_allowed_qty)
            formatted_qty = denormalize_prediction(db, product, adjusted_pred)

            suggested_sup = None
            if supplier_ids:
                suggested_sup = next((s for s in product.suppliers if s.id in supplier_ids), None)
            if not suggested_sup and product.suppliers:
                suggested_sup = product.suppliers[0]

            suggestions.append({
                "product_id": product.id,
                "product_code": product.code,
                "product_name": product.product_name,
                "group_id": product.group_id,
                "group_name": product.group.group_name if product.group else None,
                "suggested_supplier_id": suggested_sup.id if suggested_sup else None,
                "suggested_supplier_name": suggested_sup.supplier_name if suggested_sup else None,
                "order_date": str(target_date),
                "current_stock": stock_info["current_stock"],
                "daily_consumption_rate": stock_info["daily_consumption_rate"],
                **formatted_qty,
            })

        return {
            "target_date": str(target_date),
            "context": {
                "weather": weather_today,
                "is_end_of_month": bool(calendar_today["is_end_of_month"]),
                "days_to_special_date": calendar_today["days_to_special_date"],
            },
            "total_suggested_items": len(suggestions),
            "suggestions": suggestions,
        }, 200
