import os

from flask import Flask

from admin_seed import create_initial_admin
from routes.order.order_routes import orders_bp
from routes.users.user_routes import users_bp
from routes.auth.auth_routes import auth_bp
from routes.client_accounts.client_accounts import client_accounts_bp
from routes.client.client_routes import clients_bp
from routes.movement.movement_routes import movements_bp
from routes.group.group_routes import groups_bp
from routes.product.product_routes import products_bp
from routes.register.register_routes import registers_bp
from routes.monthly_record.monthly_record_routes import accounting_bp
from routes.supplier.supplier_routes import suppliers_bp
from routes.stock.stock_routes import stocks_bp

from tf_model.model_instance import model_manager

from database.init import database_init
from flask_cors import CORS

database_init()
app = Flask(__name__)
FRONTEND_URL = os.getenv("FRONTEND_URL", "https://d3qcadr2ljphyx.cloudfront.net")
CORS(app, resources={r"/*": {
    "origins": [
        "https://tesis-fe.amplify.app",
        "https://d3qcadr2ljphyx.cloudfront.net"
    ],
    "methods": ["GET", "HEAD", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    "allow_headers": ["Content-Type", "Authorization"]
}}, supports_credentials=True)


# Registramos el blueprint
app.register_blueprint(auth_bp)
app.register_blueprint(users_bp)
app.register_blueprint(clients_bp)
app.register_blueprint(client_accounts_bp)
app.register_blueprint(movements_bp)
app.register_blueprint(groups_bp)
app.register_blueprint(products_bp)
app.register_blueprint(registers_bp)
app.register_blueprint(accounting_bp)

app.register_blueprint(suppliers_bp)
app.register_blueprint(stocks_bp)
app.register_blueprint(orders_bp)

create_initial_admin()

def warmup_model():
    """Carga el modelo en memoria al arrancar si ya fue entrenado."""
    try:
        model_manager.load()
        print("Modelo cargado correctamente al iniciar.")
    except Exception as e:
        print(f"Advertencia: no se pudo precargar el modelo: {e}")

warmup_model()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
