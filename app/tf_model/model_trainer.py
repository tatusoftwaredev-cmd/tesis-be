import random
from datetime import date, timedelta
from database.db_manager import SessionLocal
from database.models.product.product_model import ProductModel
from database.models.order.order_model import OrderModel, OrderStatus
from tf_model.model_manager import ModelManager
from tf_model.data_processor import (
    normalize_quantity,
    process_features_for_product,
    get_calendar_features,
    get_weather_features,
)


def generate_synthetic_dataset(products: list[ProductModel], samples_per_product: int = 80):
    """
    Genera datos de entrenamiento sintéticos pero realistas basados en tus productos actuales
    y las reglas de negocio (fin de mes, 5 fechas festivas y clima de Chaco).
    """
    X_syn, y_syn, weights_syn = [], [], []
    today = date.today()

    for product in products:
        suppliers_count = len(product.suppliers) if product.suppliers else 1
        # Consumo base diario estimado según el formato del producto
        fmt = product.format.value if hasattr(product.format, "value") else str(product.format)
        base_daily_rate = random.uniform(4.0, 20.0) if "BUNDLE" in fmt else random.uniform(2.0, 15.0)

        for _ in range(samples_per_product):
            # Elegimos una fecha aleatoria dentro de los últimos 365 días
            random_days_ago = random.randint(1, 365)
            sim_date = today - timedelta(days=random_days_ago)
            cal = get_calendar_features(sim_date)

            # Simulamos clima estacional acorde a Chaco
            is_summer = sim_date.month in [1, 2, 3, 10, 11, 12]
            sim_temp = random.uniform(28.0, 41.0) if is_summer else random.uniform(14.0, 28.0)
            sim_rain = random.choice([0.0, 0.0, 0.0, random.uniform(5.0, 45.0)])

            # Ajustamos la velocidad de venta simulada según reglas del negocio
            effective_rate = base_daily_rate
            if cal["is_end_of_month"] == 1:
                effective_rate *= 0.70  # Cae 30% a fin de mes
            if cal["days_to_special_date"] <= 7:
                effective_rate *= 1.65  # Sube 65% en la semana previa a fechas festivas
            if sim_temp >= 34.0:
                effective_rate *= 1.15  # Mayor rotación por calor extremo
            if sim_rain >= 20.0:
                effective_rate *= 0.85  # Menor circulación por lluvia fuerte

            days_since_count = random.randint(3, 7)
            stock_delta = round(effective_rate * days_since_count, 2)
            # Simulamos un stock actual que a veces alcanza y a veces exige reponer
            current_stock = round(random.uniform(0.0, effective_rate * 6.0), 2)

            # Objetivo: cubrir 7 días de consumo proyectado menos el stock disponible
            coverage_days = 7
            target_order = max(0.0, (effective_rate * coverage_days) - current_stock)
            if target_order > 0:
                target_order = round(target_order * random.uniform(0.92, 1.08), 2)

            # Escala histórica simulada coherente con la demanda base
            avg_order_sim = round(effective_rate * coverage_days * random.uniform(0.85, 1.15), 2)
            # Pequeño ruido realista (±8%) para mejorar la generalización
            if target_order > 0:
                target_order = round(target_order * random.uniform(0.92, 1.08), 2)

            sim_coverage_days = random.choice([1.5, 3.5, 5.0, 7.0])
            target_order = max(0.0, (effective_rate * sim_coverage_days) - current_stock)
            if target_order > 0:
                target_order = round(target_order * random.uniform(0.92, 1.08), 2)

            avg_order_sim = round(effective_rate * sim_coverage_days * random.uniform(0.85, 1.15), 2)

            features = [
                float(product.id),
                float(product.group_id),
                float(suppliers_count),
                current_stock,
                stock_delta,
                round(effective_rate, 2),
                float(cal["day_of_month"]),
                float(cal["is_end_of_month"]),
                float(cal["day_of_week"]),
                float(cal["days_to_special_date"]),
                round(sim_temp, 2),
                round(sim_rain, 2),
                avg_order_sim,
                sim_coverage_days
            ]

            X_syn.append(features)
            y_syn.append(target_order)
            weights_syn.append(1.0)  # Peso base para datos sintéticos

    return X_syn, y_syn, weights_syn


def collect_real_dataset(db):
    """Extrae ejemplos reales desde OrderModel aplicando mayor peso a pedidos corregidos."""
    X_real, y_real, weights_real = [], [], []
    weather_cache_by_date = {}

    orders = (
        db.query(OrderModel)
        .filter(OrderModel.status != OrderStatus.CANCELED)
        .all()
    )

    for order in orders:
        if not order.product:
            continue

        date_key = str(order.order_date)
        if date_key not in weather_cache_by_date:
            weather_cache_by_date[date_key] = get_weather_features(order.order_date)

        features = process_features_for_product(
            db,
            order.product,
            order.order_date,
            weather_cache=weather_cache_by_date[date_key],
        )
        target_qty = normalize_quantity(order, order.product.format)

        # Mayor prioridad si el usuario corrigió manualmente la sugerencia
        weight = 6.0 if order.was_corrected else 3.0

        X_real.append(features)
        y_real.append(target_qty)
        weights_real.append(weight)

    return X_real, y_real, weights_real


def train_order_model(epochs: int = 60, min_real_samples: int = 50):
    """
    Entrena la red neuronal combinando datos reales y sintéticos (si hay pocos reales),
    y guarda el modelo y escalador en disco.
    """
    with SessionLocal() as db:
        products = db.query(ProductModel).all()
        if not products:
            return {"error": "No hay productos cargados en la base de datos para entrenar."}, 400

        X_real, y_real, weights_real = collect_real_dataset(db)
        real_count = len(X_real)

        X_total, y_total, weights_total = list(X_real), list(y_real), list(weights_real)
        used_synthetic = False

        # Si hay pocos pedidos reales, complementamos con datos sintéticos coherentes
        if real_count < min_real_samples:
            X_syn, y_syn, weights_syn = generate_synthetic_dataset(products, samples_per_product=80)
            X_total.extend(X_syn)
            y_total.extend(y_syn)
            weights_total.extend(weights_syn)
            used_synthetic = True

        # Mezclamos aleatoriamente el dataset antes de entrenar
        combined = list(zip(X_total, y_total, weights_total))
        random.shuffle(combined)
        X_shuffled, y_shuffled, weights_shuffled = zip(*combined)

        manager = ModelManager(input_dim=14)
        history = manager.train(
            list(X_shuffled),
            list(y_shuffled),
            sample_weights=list(weights_shuffled),
            epochs=epochs,
            batch_size=32,
        )
        manager.save()

        final_mae = round(float(history.history["mae"][-1]), 2)

        return {
            "message": "Modelo entrenado y guardado correctamente.",
            "real_orders_used": real_count,
            "synthetic_data_included": used_synthetic,
            "total_training_samples": len(X_shuffled),
            "mean_absolute_error": final_mae,
        }, 200
