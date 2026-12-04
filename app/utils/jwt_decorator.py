from functools import wraps
from flask import request, jsonify
import jwt
import os

SECRET_KEY = os.getenv("SECRET_KEY", "mi_clave_super_secreta")

def token_required(roles=None):
    """
    roles: lista de roles permitidos, ej. ["ADMIN"] o ["ADMIN", "EMPL"]
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if request.method == "OPTIONS":
                return "", 200
            token = None

            # El token debe venir en el header Authorization: Bearer <token>
            if "Authorization" in request.headers:
                auth_header = request.headers["Authorization"]
                if auth_header.startswith("Bearer "):
                    token = auth_header.split(" ")[1]

            if not token:
                return jsonify({"error": "Token faltante"}), 401

            try:
                payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
                request.user = payload

                # Validar rol si se especifica
                if roles and payload.get("role") not in roles:
                    return jsonify({"error": "Acceso denegado: rol insuficiente"}), 403

            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Token expirado"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"error": "Token inválido"}), 401

            return f(*args, **kwargs)
        return decorated
    return decorator

