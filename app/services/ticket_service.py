import uuid

from app.enums import TicketStatus
from app.exceptions import ForbiddenError, NotFoundError, UnprocessableEntityError
from app.models.ticket import Ticket
from app.repositories.ticket_repository import TicketRepository
from app.schemas.ticket import (
    PaginatedTicketResponse,
    TicketCreate,
    TicketListParams,
    TicketRead,
    TicketUpdate,
)


class TicketService:
    def __init__(self, repository: TicketRepository) -> None:
        self._repository = repository

    async def create(self, data: TicketCreate) -> TicketRead:
        ticket = await self._repository.create(data)
        return TicketRead.model_validate(ticket)

    async def get_by_id(self, ticket_id: uuid.UUID) -> TicketRead:
        ticket = await self._get_ticket_or_404(ticket_id)
        return TicketRead.model_validate(ticket)

    async def list(self, params: TicketListParams) -> PaginatedTicketResponse:
        tickets, total = await self._repository.list(params)
        return PaginatedTicketResponse(
            items=[TicketRead.model_validate(ticket) for ticket in tickets],
            total=total,
            page=params.page,
            size=params.size,
        )

    async def update(self, ticket_id: uuid.UUID, data: TicketUpdate) -> TicketRead:
        ticket = await self._get_ticket_or_404(ticket_id)
        self._validate_update_allowed(ticket, data)
        updated = await self._repository.update(ticket, data)
        return TicketRead.model_validate(updated)

    async def delete(self, ticket_id: uuid.UUID) -> None:
        ticket = await self._get_ticket_or_404(ticket_id)
        self._validate_delete_allowed(ticket)
        await self._repository.delete(ticket)

    async def _get_ticket_or_404(self, ticket_id: uuid.UUID) -> Ticket:
        ticket = await self._repository.get_by_id(ticket_id)
        if ticket is None:
            raise NotFoundError(f"Ticket with id '{ticket_id}' not found")
        return ticket

    def _validate_update_allowed(self, ticket: Ticket, data: TicketUpdate) -> None:
        if ticket.status != TicketStatus.DONE:
            return

        if data.status in (TicketStatus.NEW, TicketStatus.IN_PROGRESS):
            raise UnprocessableEntityError(
                "A ticket with status 'done' cannot be changed back to 'new' or 'in progress'"
            )

        raise ForbiddenError("Tickets with status 'done' cannot be modified")

    def _validate_delete_allowed(self, ticket: Ticket) -> None:
        if ticket.status == TicketStatus.DONE:
            raise ForbiddenError("Tickets with status 'done' cannot be deleted")
