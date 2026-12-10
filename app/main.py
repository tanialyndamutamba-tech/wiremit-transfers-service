from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from decimal import Decimal, InvalidOperation
from app.database import get_connection, initialise_database
from app.fees import calculate_fee

app = FastAPI(title="Wiremit Transfers Service")

VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}

class TransferRequest(BaseModel):
    customerId: int = Field(gt=0)
    recipientId: int = Field(gt=0)
    amount: Decimal = Field(
        ge=Decimal("10"),
        le=Decimal("1000")
    )

@app.get("/health")
def health_check():
    connection = get_connection()
    try:
        connection.execute("SELECT 1")
        return {"status": "ok"}
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )
    finally:
        connection.close()

@app.post("/transfers", status_code=201)
def create_transfer(transfer: TransferRequest):
    try:
        amount = transfer.amount.quantize(Decimal("0.01"))

        if amount != transfer.amount:
            raise HTTPException(
                status_code=400,
                detail="Amount must have no more than two decimal places"
            )

        amount_cents = int(amount * 100)
        fee = calculate_fee(amount)
        fee_cents = int(fee * 100)
        total_cents = amount_cents + fee_cents

        connection = get_connection()

        try:
            customer = connection.execute(
                "SELECT id FROM customers WHERE id = ?",
                (transfer.customerId,)
            ).fetchone()

            if not customer:
                raise HTTPException(
                    status_code=400,
                    detail="Customer does not exist"
                )

            recipient = connection.execute(
                """
                SELECT id FROM recipients
                WHERE id = ? AND customer_id = ?
                """,
                (transfer.recipientId, transfer.customerId)
            ).fetchone()

            if not recipient:
                raise HTTPException(
                    status_code=400,
                    detail="Recipient does not belong to this customer"
                )

            cursor = connection.execute(
                """
                INSERT INTO transfers
                (customer_id, recipient_id, amount_cents,
                 fee_cents, total_cents, status)
                VALUES (?, ?, ?, ?, ?, 'PENDING')
                """,
                (
                    transfer.customerId,
                    transfer.recipientId,
                    amount_cents,
                    fee_cents,
                    total_cents
                )
            )

            connection.commit()
            transfer_id = cursor.lastrowid

            return {
                "id": transfer_id,
                "customerId": transfer.customerId,
                "recipientId": transfer.recipientId,
                "amount": f"{amount:.2f}",
                "fee": f"{fee:.2f}",
                "total": f"{Decimal(total_cents) / 100:.2f}",
                "status": "PENDING"
            }

        finally:
            connection.close()

    except HTTPException:
        raise
    except (InvalidOperation, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Invalid amount"
        )

@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    connection = get_connection()

    try:
        transfer = connection.execute(
            """
            SELECT id, customer_id, recipient_id,
                   amount_cents, fee_cents, total_cents,
                   status, created_at
            FROM transfers
            WHERE id = ?
            """,
            (transfer_id,)
        ).fetchone()

        if not transfer:
            raise HTTPException(
                status_code=404,
                detail="Transfer not found"
            )

        return {
            "id": transfer["id"],
            "customerId": transfer["customer_id"],
            "recipientId": transfer["recipient_id"],
            "amount": f'{transfer["amount_cents"] / 100:.2f}',
            "fee": f'{transfer["fee_cents"] / 100:.2f}',
            "total": f'{transfer["total_cents"] / 100:.2f}',
            "status": transfer["status"],
            "createdAt": transfer["created_at"]
        }

    finally:
        connection.close()

@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    connection = get_connection()

    try:
        transfer = connection.execute(
            """
            SELECT id, status
            FROM transfers
            WHERE id = ?
            """,
            (transfer_id,)
        ).fetchone()

        if not transfer:
            raise HTTPException(
                status_code=404,
                detail="Transfer not found"
            )

        if transfer["status"] != "PENDING":
            raise HTTPException(
                status_code=409,
                detail="Only PENDING transfers can be cancelled"
            )

        connection.execute(
            """
            UPDATE transfers
            SET status = 'CANCELLED'
            WHERE id = ?
            """,
            (transfer_id,)
        )

        connection.commit()

        return {
            "message": "Transfer cancelled successfully",
            "transferId": transfer_id,
            "status": "CANCELLED"
        }

    finally:
        connection.close()

@app.get("/customers/{customer_id}/transfers")
def get_customer_transfers(
    customer_id: int,
    status: str | None = None
):
    connection = get_connection()

    try:
        customer = connection.execute(
            "SELECT id FROM customers WHERE id = ?",
            (customer_id,)
        ).fetchone()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        query = """
            SELECT id, customer_id, recipient_id,
                   amount_cents, fee_cents, total_cents,
                   status, created_at
            FROM transfers
            WHERE customer_id = ?
        """

        parameters = [customer_id]

        if status:
            status = status.upper()

            if status not in VALID_STATUSES:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid transfer status"
                )

            query += " AND status = ?"
            parameters.append(status)

        query += " ORDER BY created_at DESC, id DESC"

        transfers = connection.execute(
            query,
            parameters
        ).fetchall()

        return [
            {
                "id": transfer["id"],
                "customerId": transfer["customer_id"],
                "recipientId": transfer["recipient_id"],
                "amount": f'{transfer["amount_cents"] / 100:.2f}',
                "fee": f'{transfer["fee_cents"] / 100:.2f}',
                "total": f'{transfer["total_cents"] / 100:.2f}',
                "status": transfer["status"],
                "createdAt": transfer["created_at"]
            }
            for transfer in transfers
        ]

    finally:
        connection.close()

@app.on_event("startup")
def startup_event():
    initialise_database()
