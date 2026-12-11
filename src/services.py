from typing import Any

from backend.database import SessionLocal
from backend.models import Customer, Order, Ticket


def get_customer(customer_id: str) -> dict[str, Any]:
    with SessionLocal() as session:
        row = session.get(Customer, customer_id)

        if not row:
            return {"error": "customer not found"}

        return {
            "customer_id": row.customer_id,
            "name": row.name,
            "email": row.email,
            "segment": row.segment,
        }


def get_order(order_id: str) -> dict[str, Any]:
    with SessionLocal() as session:
        row = session.get(Order, order_id)

        if not row:
            return {"error": "order not found"}

        return {
            "order_id": row.order_id,
            "customer_id": row.customer_id,
            "product": row.product,
            "amount": row.amount,
            "status": row.status,
            "promised_date": row.promised_date,
            "carrier_status": row.carrier_status,
        }


def get_support_history(customer_id: str) -> list[dict[str, Any]]:
    with SessionLocal() as session:
        rows = (
            session.query(Ticket)
            .filter(Ticket.customer_id == customer_id)
            .order_by(Ticket.created_at.desc())
            .all()
        )

        return [
            {
                "ticket_id": row.ticket_id,
                "issue": row.issue,
                "status": row.status,
                "created_at": (
                    row.created_at.isoformat(sep=" ", timespec="seconds")
                    if row.created_at
                    else None
                ),
            }
            for row in rows
        ]


def create_ticket(customer_id: str, issue: str) -> dict[str, Any]:
    if not issue.strip():
        return {"error": "issue cannot be empty"}

    with SessionLocal() as session:
        customer = session.get(Customer, customer_id)

        if not customer:
            return {"error": "customer not found"}

        ticket = Ticket(
            customer_id=customer_id,
            issue=issue.strip(),
            status="open",
        )

        session.add(ticket)
        session.flush()

        ticket.ticket_id = f"TKT-{ticket.id:04d}"

        session.commit()

        return {
            "ticket_id": ticket.ticket_id,
            "customer_id": customer_id,
            "status": "open",
            "message": "ticket created",
        }
