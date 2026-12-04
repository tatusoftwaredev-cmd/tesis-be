from datetime import date, timedelta
import requests
from database.models.product.product_model import ProductModel, ProductFormat
from database.models.stock.stock_model import StockModel
from database.models.order.order_model import OrderModel, OrderStatus


def normalize_quantity(record, product_format: ProductFormat) -> float:
    """Convierte cualquier registro de StockModel u OrderModel a una cantidad neta homogénea."""
    fmt = product_format.value if hasattr(product_format, "value") else str(product_format)

    if fmt == "UNITS":
        return float(record.unit_amount or 0.0)
    elif fmt == "KILOS":
        return float(record.kilo_amount or 0.0)
    elif fmt == "BUNDLE_UNITS":
        bundles = float(record.bundle_amount or 0.0)
        units_per_bundle = float(record.bundle_unit or 1.0)
        return bundles * units_per_bundle
    elif fmt == "BUNDLE_KILOS":
        bundles = float(record.bundle_amount or 0.0)
        kilos_per_bundle = float(record.bundle_size or 1.0)
        return bundles * kilos_per_bundle
    return 0.0


def _calculate_easter(year: int) -> date:
    """Calcula el Domingo de Pascua para un año dado (Algoritmo de Meeus/Jones/Butcher)."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)


def _nth_sunday_of_month(year: int, month: int, n: int) -> date:
    """Devuelve el n-ésimo domingo de un mes (ej. 3er domingo de junio o octubre)."""
    first_day = date(year, month, 1)
    days_until_sunday = (6 - first_day.weekday()) % 7
    first_sunday = first_day + timedelta(days=days_until_sunday)
    return first_sunday + timedelta(weeks=n - 1)


def get_special_dates_for_year(year: int) -> list[date]:
    """Devuelve las 5 fechas festivas clave en Argentina para el año indicado."""
    easter = _calculate_easter(year)
    fathers_day = _nth_sunday_of_month(year, 6, 3)   # 3er domingo de junio
    mothers_day = _nth_sunday_of_month(year, 10, 3)  # 3er domingo de octubre
    christmas_eve = date(year, 12, 24)               # Noche Buena
    new_years_eve = date(year, 12, 31)               # Noche Vieja

    return [easter, fathers_day, mothers_day, christmas_eve, new_years_eve]


def get_calendar_features(target_date: date) -> dict:
    """Extrae variables de altura del mes, día de semana y cercanía a las 5 fechas festivas."""
    special_dates = get_special_dates_for_year(target_date.year) + get_special_dates_for_year(target_date.year + 1)
    future_events = [d for d in special_dates if d >= target_date]
    days_to_special = min((d - target_date).days for d in future_events) if future_events else 365

    days_to_special_capped = min(days_to_special, 30)

    return {
        "day_of_month": target_date.day,
        "is_end_of_month": 1 if target_date.day >= 23 else 0,
        "day_of_week": target_date.weekday(),
        "days_to_special_date": days_to_special_capped,
    }


def get_weather_features(target_date: date, lat: float = -27.45, lon: float = -58.98) -> dict:
    """Obtiene pronóstico o historial de 3 días (temperatura máxima y lluvia) desde Open-Meteo."""
    end_date = target_date + timedelta(days=2)
    today = date.today()

    if target_date >= today - timedelta(days=5):
        url = "https://open-meteo.com"
    else:
        url = "https://open-meteo.com"

    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": target_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "daily": "temperature_2m_max,precipitation_sum",
        "timezone": "America/Argentina/Cordoba",
    }

    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        daily = response.json().get("daily", {})
        temps = [t for t in daily.get("temperature_2m_max", []) if t is not None]
        rains = [r for r in daily.get("precipitation_sum", []) if r is not None]

        avg_temp_max = sum(temps) / len(temps) if temps else 25.0
        total_rain_mm = sum(rains) if rains else 0.0
        return {"forecast_temp_max": round(avg_temp_max, 2), "forecast_rain_mm": round(total_rain_mm, 2)}
    except Exception:
        return {"forecast_temp_max": 25.0, "forecast_rain_mm": 0.0}


def _estimate_fallback_rate(db, product: ProductModel, target_date: date) -> float:
    """
    Estima una tasa diaria de consumo cuando no hay al menos 2 conteos físicos en StockModel.
    1) Intenta inferirla desde pedidos previos en OrderModel.
    2) Si tampoco hay pedidos, usa una rotación base conservadora según el formato del producto.
    """
    past_orders = (
        db.query(OrderModel)
        .filter(
            OrderModel.product_id == product.id,
            OrderModel.status != OrderStatus.CANCELED,
            OrderModel.order_date < target_date,
        )
        .order_by(OrderModel.order_date.desc())
        .limit(5)
        .all()
    )

    if past_orders:
        total_ordered = sum(normalize_quantity(o, product.format) for o in past_orders)
        oldest_order_date = past_orders[-1].order_date
        days_span = max(1, (target_date - oldest_order_date).days)
        return total_ordered / days_span

    # Si es un producto 100% nuevo sin historial, asignamos 1 unidad/kilo o 1 bulto base por día
    fmt = product.format.value if hasattr(product.format, "value") else str(product.format)
    if fmt == "BUNDLE_UNITS":
        # Buscamos el último registro de stock si existe para saber cuántas unidades trae el bulto
        sample = db.query(StockModel).filter_by(product_id=product.id).first()
        per_bundle = float(sample.bundle_unit) if (sample and sample.bundle_unit) else 1.0
        return 1.0 * per_bundle
    elif fmt == "BUNDLE_KILOS":
        sample = db.query(StockModel).filter_by(product_id=product.id).first()
        per_bundle = float(sample.bundle_size) if (sample and sample.bundle_size) else 1.0
        return 1.0 * per_bundle

    return 1.0


def get_stock_metrics(db, product: ProductModel, target_date: date) -> dict:
    """Calcula stock actual, consumo desde el conteo anterior y tasa diaria de venta."""
    recent_stocks = (
        db.query(StockModel)
        .filter(StockModel.product_id == product.id, StockModel.stock_date <= target_date)
        .order_by(StockModel.stock_date.desc(), StockModel.id.desc())
        .limit(2)
        .all()
    )

    past_orders = (
        db.query(OrderModel)
        .filter(
            OrderModel.product_id == product.id,
            OrderModel.order_date < target_date,
            OrderModel.status != OrderStatus.CANCELED,
        )
        .order_by(OrderModel.order_date.desc())
        .limit(10)  # Últimos 10 pedidos reales de ese producto
        .all()
    )

    avg_order_qty = 0.0
    if past_orders:
        quantities = [normalize_quantity(o, product.format) for o in past_orders]
        avg_order_qty = sum(quantities) / len(quantities)

    # Caso 1: Hay 0 o 1 solo conteo físico -> usamos stock actual (si existe) + estimación de respaldo
    if len(recent_stocks) < 2:
        current_qty = normalize_quantity(recent_stocks[0], product.format) if recent_stocks else 0.0
        fallback_rate = _estimate_fallback_rate(db, product, target_date)
        estimated_delta = fallback_rate * 7.0  # Consumo estimado semanal equivalente

        return {
            "current_stock": round(current_qty, 2),
            "stock_delta": round(estimated_delta, 2),
            "daily_consumption_rate": round(fallback_rate, 2),
            "avg_order_qty": round(avg_order_qty, 2)
        }

    # Caso 2: Hay 2 o más conteos físicos -> cálculo real exacto
    latest_stock = recent_stocks[0]
    previous_stock = recent_stocks[1]

    current_qty = normalize_quantity(latest_stock, product.format)
    previous_qty = normalize_quantity(previous_stock, product.format)

    received_orders = (
        db.query(OrderModel)
        .filter(
            OrderModel.product_id == product.id,
            OrderModel.status == OrderStatus.RECEIVED,
            OrderModel.order_date > previous_stock.stock_date,
            OrderModel.order_date <= latest_stock.stock_date,
        )
        .all()
    )
    received_qty = sum(normalize_quantity(o, product.format) for o in received_orders)

    stock_delta = max(0.0, (previous_qty + received_qty) - current_qty)
    days_elapsed = max(1, (latest_stock.stock_date - previous_stock.stock_date).days)
    daily_rate = stock_delta / days_elapsed


    return {
        "current_stock": round(current_qty, 2),
        "stock_delta": round(stock_delta, 2),
        "daily_consumption_rate": round(daily_rate, 2),
        "avg_order_qty": round(avg_order_qty, 2)
    }



def process_features_for_product(db, product: ProductModel, target_date: date, weather_cache: dict = None) -> list[float]:
    """Construye el vector ordenado de 12 variables listo para ModelManager."""
    stock_metrics = get_stock_metrics(db, product, target_date)
    calendar_metrics = get_calendar_features(target_date)
    weather_metrics = weather_cache if weather_cache else get_weather_features(target_date)

    suppliers_count = len(product.suppliers) if product.suppliers else 0

    group_max_days = (
        float(product.group.max_coverage_days)
        if (product.group and product.group.max_coverage_days is not None)
        else 5.0
    )

    return [
        float(product.id),
        float(product.group_id),
        float(suppliers_count),
        stock_metrics["current_stock"],
        stock_metrics["stock_delta"],
        stock_metrics["daily_consumption_rate"],
        float(calendar_metrics["day_of_month"]),
        float(calendar_metrics["is_end_of_month"]),
        float(calendar_metrics["day_of_week"]),
        float(calendar_metrics["days_to_special_date"]),
        weather_metrics["forecast_temp_max"],
        weather_metrics["forecast_rain_mm"],
        float(stock_metrics["avg_order_qty"]),
        float(group_max_days)
    ]
