import pandas as pd
from datetime import datetime
from database.db_manager import SessionLocal
from database.models.supplier.supplier_model import SupplierModel
from database.models.group.group_model import GroupModel
from database.models.product.product_model import ProductModel, ProductFormat
from database.models.order.order_model import OrderModel, OrderStatus
from database.models.stock.stock_model import StockModel


def _parse_float(val):
    if val is None or str(val).strip() == "":
        return None
    try:
        return float(str(val).replace(",", ".").strip())
    except ValueError:
        return None


def _parse_date(val):
    clean = str(val).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(clean, fmt).date()
        except ValueError:
            continue
    return None


def import_data(excel_path: str = "seeds.xlsx"):
    xl = pd.ExcelFile(excel_path)
    df_groups = xl.parse("groups", dtype=str).fillna("") if "groups" in xl.sheet_names else pd.DataFrame()
    df_suppliers = xl.parse("suppliers", dtype=str).fillna("") if "suppliers" in xl.sheet_names else pd.DataFrame()
    df_products = xl.parse("products", dtype=str).fillna("") if "products" in xl.sheet_names else pd.DataFrame()
    df_orders = xl.parse("orders", dtype=str).fillna("") if "orders" in xl.sheet_names else pd.DataFrame()
    df_stocks = xl.parse("stocks", dtype=str).fillna("") if "stocks" in xl.sheet_names else pd.DataFrame()

    with SessionLocal() as db:
        # 1. Grupos (crea nuevos o actualiza max_coverage_days en los existentes)
        groups_map = {g.group_code.lower(): g for g in db.query(GroupModel).all()}
        created_groups = 0
        for _, row in df_groups.iterrows():
            g_code = row["group_code"].strip()
            g_name = row["group_name"].strip()
            if not g_code or not g_name:
                continue

            raw_days = _parse_float(row.get("max_coverage_days"))
            coverage_days = raw_days if (raw_days is not None and raw_days > 0) else 5.0

            existing_grp = groups_map.get(g_code.lower())
            if existing_grp:
                existing_grp.max_coverage_days = coverage_days
                continue

            grp = GroupModel(
                group_code=g_code,
                group_name=g_name,
                group_description=row.get("group_description", "").strip() or None,
                max_coverage_days=coverage_days,
            )
            db.add(grp)
            db.flush()
            groups_map[g_code.lower()] = grp
            created_groups += 1

        # 2. Proveedores (clave única: supplier_email)
        suppliers_map = {}
        for s in db.query(SupplierModel).all():
            suppliers_map[s.supplier_name.lower()] = s
            suppliers_map[s.supplier_email.lower()] = s

        created_suppliers = 0
        for _, row in df_suppliers.iterrows():
            s_name = row["supplier_name"].strip()
            s_email = row["supplier_email"].strip()
            if not s_name or not s_email or s_email.lower() in suppliers_map:
                continue
            sup = SupplierModel(
                supplier_name=s_name,
                supplier_email=s_email,
                phone_number=row.get("phone_number", "").strip() or None,
            )
            db.add(sup)
            db.flush()
            suppliers_map[s_name.lower()] = sup
            suppliers_map[s_email.lower()] = sup
            created_suppliers += 1

        # 3. Productos (clave única: code; si ya existe, solo vincula proveedores nuevos si faltaban)
        products_map = {p.code.lower(): p for p in db.query(ProductModel).all()}
        created_products = 0
        for idx, row in df_products.iterrows():
            p_code = row["code"].strip()
            p_name = row["product_name"].strip()
            if not p_code or not p_name:
                continue

            prod = products_map.get(p_code.lower())
            if not prod:
                try:
                    product_format = ProductFormat(row["format"].strip().upper())
                except ValueError:
                    print(f"[Products Fila {idx + 2}] Formato inválido '{row['format']}'. Saltando...")
                    continue

                group_obj = groups_map.get(row["group_code"].strip().lower())
                if not group_obj:
                    print(f"[Products Fila {idx + 2}] group_code '{row['group_code']}' no encontrado. Saltando...")
                    continue

                prod = ProductModel(
                    code=p_code,
                    product_name=p_name,
                    format=product_format,
                    group_id=group_obj.id,
                )
                db.add(prod)
                db.flush()
                products_map[p_code.lower()] = prod
                created_products += 1

            # Vincula proveedores nuevos si agregaste alguno al producto
            for s_item in row.get("suppliers", "").split(","):
                sup_obj = suppliers_map.get(s_item.strip().lower())
                if sup_obj and sup_obj not in prod.suppliers:
                    prod.suppliers.append(sup_obj)

        # 4. Pedidos (evita duplicar por combinación: order_date + product_id + supplier_id)
        existing_orders = {
            (o.order_date, o.product_id, o.supplier_id)
            for o in db.query(OrderModel.order_date, OrderModel.product_id, OrderModel.supplier_id).all()
        }
        created_orders = 0
        for idx, row in df_orders.iterrows():
            o_date = _parse_date(row.get("order_date", ""))
            p_code = row.get("product_code", "").strip().lower()
            s_key = row.get("supplier", "").strip().lower()

            prod = products_map.get(p_code)
            sup = suppliers_map.get(s_key)
            if not sup and s_key:
                for map_k, map_v in suppliers_map.items():
                    if s_key in map_k:
                        sup = map_v
                        break

            if not o_date or not prod or not sup:
                print(f"[Orders Fila {idx + 2}] Fecha, producto ('{p_code}') o proveedor ('{s_key}') inválido. Saltando...")
                continue

            order_key = (o_date, prod.id, sup.id)
            if order_key in existing_orders:
                continue  # Ya estaba cargado en la BD, se omite

            status_str = row.get("status", "RECEIVED").strip().upper() or "RECEIVED"
            try:
                status_enum = OrderStatus(status_str)
            except ValueError:
                status_enum = OrderStatus.RECEIVED

            new_order = OrderModel(
                order_date=o_date,
                product_id=prod.id,
                supplier_id=sup.id,
                status=status_enum,
                was_corrected=False,
                unit_amount=_parse_float(row.get("unit_amount")),
                kilo_amount=_parse_float(row.get("kilo_amount")),
                bundle_amount=_parse_float(row.get("bundle_amount")),
                bundle_unit=_parse_float(row.get("bundle_unit")),
                bundle_size=_parse_float(row.get("bundle_size")),
            )
            db.add(new_order)
            existing_orders.add(order_key)
            created_orders += 1

        # 5. Stocks (evita duplicar por combinación: stock_date + product_id)
        existing_stocks = {
            (st.stock_date, st.product_id)
            for st in db.query(StockModel.stock_date, StockModel.product_id).all()
        }
        created_stocks = 0
        for idx, row in df_stocks.iterrows():
            s_date = _parse_date(row.get("stock_date", ""))
            p_code = row.get("product_code", "").strip().lower()
            prod = products_map.get(p_code)

            if not s_date or not prod:
                print(f"[Stocks Fila {idx + 2}] Fecha o product_code ('{p_code}') inválido. Saltando...")
                continue

            stock_key = (s_date, prod.id)
            if stock_key in existing_stocks:
                continue  # Ya existe un conteo para ese producto en esa fecha, se omite

            new_stock = StockModel(
                stock_date=s_date,
                product_id=prod.id,
                unit_amount=_parse_float(row.get("unit_amount")),
                kilo_amount=_parse_float(row.get("kilo_amount")),
                bundle_amount=_parse_float(row.get("bundle_amount")),
                bundle_unit=_parse_float(row.get("bundle_unit")),
                bundle_size=_parse_float(row.get("bundle_size")),
            )
            db.add(new_stock)
            existing_stocks.add(stock_key)
            created_stocks += 1

        db.commit()
        print(
            f"Carga finalizada (solo registros nuevos): "
            f"+{created_groups} grupos, +{created_suppliers} proveedores, "
            f"+{created_products} productos, +{created_orders} pedidos, +{created_stocks} stocks."
        )


if __name__ == "__main__":
    import_data()
