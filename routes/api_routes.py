from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.db import get_db

from schemas.sale_schema import CreateSaleRequest
from schemas.withdrawal_schema import CreateWithdrawalRequest
from schemas.user_schema import CreateUserRequest

from controllers.sale_controller import sale_controller
from controllers.payout_controller import payout_controller
from controllers.wallet_controller import wallet_controller
from controllers.withdrawal_controller import withdrawal_controller
from controllers.recovery_controller import recovery_controller
from controllers.user_controller import user_controller

from utils.exceptions import PayoutException
from utils.response_helper import success_response, error_response

def register_routes(app):
    sales_router = APIRouter(prefix="/api/sales", tags=["Sales"])
    payout_router = APIRouter(prefix="/api/advance-payout", tags=["Advance Payouts"])
    wallet_router = APIRouter(prefix="/api/wallet", tags=["Wallet"])
    withdrawal_router = APIRouter(prefix="/api/withdraw", tags=["Withdrawals"])
    recovery_router = APIRouter(prefix="/api/recover", tags=["Recovery"])
    users_router = APIRouter(prefix="/api/users", tags=["Users"])

    @sales_router.post("/")
    def create_sale(request: CreateSaleRequest, db: Session = Depends(get_db)):
        try:
            return success_response(sale_controller.create_sale(db, request), "Sale created successfully")
        except PayoutException as e:
            return error_response(e.message, e.status_code)

    @sales_router.get("/")
    def get_sales(user_id: str = None, db: Session = Depends(get_db)):
        return success_response(sale_controller.get_sales(db, user_id), "Sales fetched successfully")

    @sales_router.patch("/{sale_id}/approve")
    def approve_sale(sale_id: str, db: Session = Depends(get_db)):
        try:
            return success_response(sale_controller.approve_sale(db, sale_id), "Sale approved successfully")
        except PayoutException as e:
            return error_response(e.message, e.status_code)

    @sales_router.patch("/{sale_id}/reject")
    def reject_sale(sale_id: str, db: Session = Depends(get_db)):
        try:
            return success_response(sale_controller.reject_sale(db, sale_id), "Sale rejected successfully")
        except PayoutException as e:
            return error_response(e.message, e.status_code)

    @payout_router.post("/process")
    def process_advance_payouts(db: Session = Depends(get_db)):
        return success_response(payout_controller.process_advance_payouts(db), "Advance payouts processed")

    @payout_router.post("/process/{user_id}")
    def process_advance_payouts_for_user(user_id: str, db: Session = Depends(get_db)):
        return success_response(payout_controller.process_advance_payouts_for_user(db, user_id), "Advance payouts processed for user")

    @wallet_router.get("/{user_id}")
    def get_wallet(user_id: str, db: Session = Depends(get_db)):
        try:
            return success_response(wallet_controller.get_wallet(db, user_id), "Wallet fetched successfully")
        except PayoutException as e:
            return error_response(e.message, e.status_code)

    @withdrawal_router.post("/")
    def request_withdrawal(request: CreateWithdrawalRequest, db: Session = Depends(get_db)):
        try:
            return success_response(withdrawal_controller.request_withdrawal(db, request), "Withdrawal requested successfully")
        except PayoutException as e:
            return error_response(e.message, e.status_code)

    @recovery_router.post("/")
    def recover_failed_payouts(db: Session = Depends(get_db)):
        return success_response(recovery_controller.recover_failed_payouts(db), "Failed payouts recovered")

    @recovery_router.post("/{user_id}")
    def recover_for_user(user_id: str, db: Session = Depends(get_db)):
        return success_response(recovery_controller.recover_for_user(db, user_id), "Failed payouts recovered for user")

    @users_router.post("/")
    def create_user(request: CreateUserRequest, db: Session = Depends(get_db)):
        return success_response(user_controller.create_user(db, request), "User created successfully")

    @users_router.get("/")
    def get_users(db: Session = Depends(get_db)):
        return success_response(user_controller.get_users(db), "Users fetched successfully")

    app.include_router(sales_router)
    app.include_router(payout_router)
    app.include_router(wallet_router)
    app.include_router(withdrawal_router)
    app.include_router(recovery_router)
    app.include_router(users_router)
