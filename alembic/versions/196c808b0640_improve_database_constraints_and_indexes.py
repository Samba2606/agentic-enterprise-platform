"""improve database constraints and indexes

Revision ID: 196c808b0640
Revises: c79802f54eee
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "196c808b0640"
down_revision: Union[str, Sequence[str], None] = "c79802f54eee"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_orders_customer_id",
        "orders",
        ["customer_id"],
        unique=False,
    )

    op.alter_column(
        "tickets",
        "ticket_id",
        existing_type=sa.VARCHAR(),
        nullable=False,
    )

    op.create_index(
        "ix_tickets_customer_id",
        "tickets",
        ["customer_id"],
        unique=False,
    )

    op.create_unique_constraint(
        "uq_tickets_ticket_id",
        "tickets",
        ["ticket_id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_tickets_ticket_id",
        "tickets",
        type_="unique",
    )

    op.drop_index(
        "ix_tickets_customer_id",
        table_name="tickets",
    )

    op.alter_column(
        "tickets",
        "ticket_id",
        existing_type=sa.VARCHAR(),
        nullable=True,
    )

    op.drop_index(
        "ix_orders_customer_id",
        table_name="orders",
    )
