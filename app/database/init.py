from database.models.monthly_record.monthly_record_model import MonthlyRecordModel
from database.models.register.register_model import RegisterModel
from database.models.movement.movement_model import MovementModel
from database.models.user.user_model import UserModel
from database.models.client.client_model import ClientModel
from database.models.product.product_model import ProductModel
from database.models.group.group_model import GroupModel
from database.models.open_account.open_account_model import OpenAccountModel
from database.models.invoice_account.invoice_account_model import InvoiceAccountModel
from database.models.supplier_product.supplier_product import supplier_product
from database.models.supplier.supplier_model import SupplierModel
from database.models.stock.stock_model import StockModel
from database.models.order.order_model import OrderModel
from database.db_manager import Base, engine




def database_init():
    Base.metadata.create_all(bind=engine)