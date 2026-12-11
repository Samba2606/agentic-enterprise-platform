
import sqlite3
from datetime import datetime

from src.config import DATABASE_PATH
from backend.database import SessionLocal
from backend.models import Customer, Order, Ticket


def migrate_data():
    sqlite_conn = sqlite3.connect(DATABASE_PATH)
    sqlite_conn.row_factory = sqlite3.Row

    session = SessionLocal()

    try:
        # Read existing SQLite records
        customers = sqlite_conn.execute(
            "SELECT * FROM customers"
        ).fetchall()

        orders = sqlite_conn.execute(
            "SELECT * FROM orders"
        ).fetchall()

        tickets = sqlite_conn.execute(
            "SELECT * FROM tickets"
        ).fetchall()

        # Copy customers
        for row in customers:
            session.add(Customer(
                customer_id=row["customer_id"],
                name=row["name"],
                email=row["email"],
                segment=row["segment"]
            ))

        # Copy orders
        for row in orders:
            session.add(Order(
                order_id=row["order_id"],
                customer_id=row["customer_id"],
                product=row["product"],
                amount=row["amount"],
                status=row["status"],
                promised_date=row["promised_date"],
                carrier_status=row["carrier_status"]
            ))

        # Copy tickets
        for row in tickets:
            created_at = datetime.fromisoformat(row["created_at"])

            session.add(Ticket(
                id=row["id"],
                ticket_id=row["ticket_id"],
                customer_id=row["customer_id"],
                issue=row["issue"],
                status=row["status"],
                created_at=created_at
            ))

        session.commit()

        # Adjust ticket ID sequence after copying explicit IDs
        from sqlalchemy import text

        session.execute(text("""
            SELECT setval(
                pg_get_serial_sequence('tickets', 'id'),
                COALESCE((SELECT MAX(id) FROM tickets), 1),
                true
            )
        """))
        session.commit()

        print("Migration completed successfully!")
        print(f"Customers copied: {len(customers)}")
        print(f"Orders copied: {len(orders)}")
        print(f"Tickets copied: {len(tickets)}")

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()
        sqlite_conn.close()


if __name__ == "__main__":
    migrate_data()
