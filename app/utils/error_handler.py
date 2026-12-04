from functools import wraps
from flask import jsonify
from sqlalchemy.exc import IntegrityError

def handle_api_errors(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except LookupError as e:
            return jsonify({"error": str(e)}), 404
        except IntegrityError:
            return jsonify({"error": "Conflicto de datos: ya existe un registro con esos valores únicos."}), 409
        except Exception as e:
            print(f"[API ERROR] {fn.__name__}: {e}")
            return jsonify({"error": "Error interno del servidor."}), 500
    return wrapper
