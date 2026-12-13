from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.dependencies import get_current_user, CurrentUser
from backend.models import ApprovalRequest, Customer, Ticket


router = APIRouter()


class ApprovalCreateRequest(BaseModel):
    customer_id: str = Field(..., min_length=1)
    issue: str = Field(..., min_length=1, max_length=1000)

    @field_validator("customer_id", "issue")
    @classmethod
    def strip_values(cls, value: str):
        return value.strip()


class ApprovalResponse(BaseModel):
    approval_id: int
    status: str
    message: str
    ticket_id: str | None = None


@router.post(
    "",
    response_model=ApprovalResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_approval_request(
    data: ApprovalCreateRequest,
    current_user: CurrentUser = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    customer = session.get(Customer, data.customer_id)

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

    approval = ApprovalRequest(
        user_id=current_user["id"],
        customer_id=data.customer_id,
        issue=data.issue,
        status="pending",
    )

    session.add(approval)
    session.commit()
    session.refresh(approval)

    return ApprovalResponse(
        approval_id=approval.id,
        status=approval.status,
        message="Approval request created. Explicit approval is required.",
    )


@router.post(
    "/{approval_id}/approve",
    response_model=ApprovalResponse,
)
def approve_request(
    approval_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    approval = (
        session.query(ApprovalRequest)
        .filter(
            ApprovalRequest.id == approval_id,
            ApprovalRequest.user_id == current_user["id"],
        )
        .with_for_update()
        .first()
    )

    if not approval:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval request not found",
        )

    if approval.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This approval request has already been processed",
        )

    customer = session.get(Customer, approval.customer_id)

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

    try:
        # Create ticket with a temporary unique ID.
        ticket = Ticket(
            ticket_id=f"TEMP-{uuid4().hex}",
            customer_id=approval.customer_id,
            issue=approval.issue,
            status="open",
        )

        session.add(ticket)
        session.flush()

        # Generate the final ticket ID.
        ticket.ticket_id = f"TKT-{ticket.id:04d}"

        # Save the ticket ID update before updating the approval FK.
        session.flush()

        approval.status = "approved"
        approval.ticket_id = ticket.ticket_id

        session.commit()

        return ApprovalResponse(
            approval_id=approval.id,
            status=approval.status,
            message="Approval completed. Support ticket created.",
            ticket_id=ticket.ticket_id,
        )

    except Exception:
        session.rollback()
        raise


@router.post(
    "/{approval_id}/reject",
    response_model=ApprovalResponse,
)
def reject_request(
    approval_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    approval = (
        session.query(ApprovalRequest)
        .filter(
            ApprovalRequest.id == approval_id,
            ApprovalRequest.user_id == current_user["id"],
        )
        .with_for_update()
        .first()
    )

    if not approval:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval request not found",
        )

    if approval.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This approval request has already been processed",
        )

    approval.status = "rejected"
    session.commit()

    return ApprovalResponse(
        approval_id=approval.id,
        status=approval.status,
        message="Approval request rejected. No ticket was created.",
    )
