import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from app.dependencies.auth import get_current_admin
from app.dependencies.tickets import get_ticket_service
from app.schemas.ticket import (
    PaginatedTicketResponse,
    TicketCreate,
    TicketListParams,
    TicketRead,
    TicketUpdate,
)
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    data: TicketCreate,
    service: Annotated[TicketService, Depends(get_ticket_service)],
) -> TicketRead:
    return await service.create(data)


@router.get("", response_model=PaginatedTicketResponse)
async def list_tickets(
    params: Annotated[TicketListParams, Depends()],
    service: Annotated[TicketService, Depends(get_ticket_service)],
) -> PaginatedTicketResponse:
    return await service.list(params)


@router.get("/{ticket_id}", response_model=TicketRead)
async def get_ticket(
    ticket_id: uuid.UUID,
    service: Annotated[TicketService, Depends(get_ticket_service)],
) -> TicketRead:
    return await service.get_by_id(ticket_id)


@router.patch("/{ticket_id}", response_model=TicketRead)
async def update_ticket(
    ticket_id: uuid.UUID,
    data: TicketUpdate,
    service: Annotated[TicketService, Depends(get_ticket_service)],
) -> TicketRead:
    return await service.update(ticket_id, data)


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ticket(
    ticket_id: uuid.UUID,
    _: Annotated[str, Depends(get_current_admin)],
    service: Annotated[TicketService, Depends(get_ticket_service)],
) -> Response:
    await service.delete(ticket_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
