# services/bill/bill_services.py
from datetime import date
from database.db_manager import SessionLocal
from database.models.invoice_account.invoice_account_model import InvoiceAccountModel
from database.models.movement.movement_model import MovementModel
from database.models.bill.bill_model import BillModel
from repositories.bill.bill_repository import BillRepository
from domain.bill.bill_entity import BillEntity


def liquidate_invoice_account(account_id):
    with SessionLocal() as db:
        bill_repo = BillRepository(db)

        # 1. Validar existencia de la cuenta de facturación
        account = db.query(InvoiceAccountModel).filter_by(id=account_id).first()
        if not account:
            return {"error": "Cuenta de facturación no encontrada"}, 404

        current_balance = account.balance
        if current_balance == 0:
            return {"error": "La cuenta está en cero, no hay consumos para liquidar"}, 400

        # 2. Persistir la nueva factura (Bill)
        bill_entity = BillEntity(
            invoice_account_id=account_id,
            date=date.today(),
            balance=current_balance
        )
        bill_repo.create_bill(bill_entity)

        # 3. Eliminar los Tickets acumulados de la tabla movement
        db.query(MovementModel).filter_by(invoice_account_id=account_id).delete()

        # 4. Reiniciar el balance de la cuenta a cero
        account.balance = 0.0
        db.commit()
        db.refresh(account)

        # 5. Obtener el historial completo actualizado de facturas cerradas
        historical_bills = bill_repo.get_bills_by_account(account_id)

        # 6. Estructura exacta que espera el Frontend para actualizar el .map()
        return {
            "id": account_id,
            "balance": 0.0,
            "movements": [],
            "bills": [
                {
                    "id": b.id,
                    "date": str(b.date),
                    "balance": b.balance
                }
                for b in historical_bills
            ],
            "message": f"Facturación liquidada con éxito por ${current_balance}."
        }, 200
