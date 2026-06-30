import uuid

from sqlalchemy import Select, case, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.enums import SortOrder, TicketPriority, TicketSortBy
from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate, TicketListParams, TicketUpdate


class TicketRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, data: TicketCreate) -> Ticket:
        ticket = Ticket(
            title=data.title,
            description=data.description,
            status=data.status,
            priority=data.priority,
        )
        self._session.add(ticket)
        await self._session.flush()
        await self._session.refresh(ticket)
        return ticket

    async def get_by_id(self, ticket_id: uuid.UUID) -> Ticket | None:
        return await self._session.get(Ticket, ticket_id)

    async def list(self, params: TicketListParams) -> tuple[list[Ticket], int]:
        filters = self._build_filters(params)

        count_stmt = select(func.count()).select_from(Ticket).where(*filters)
        total = (await self._session.execute(count_stmt)).scalar_one()

        stmt = select(Ticket).where(*filters)
        stmt = self._apply_sorting(stmt, params)
        stmt = stmt.offset((params.page - 1) * params.size).limit(params.size)

        result = await self._session.execute(stmt)
        return list(result.scalars().all()), total

    async def update(self, ticket: Ticket, data: TicketUpdate) -> Ticket:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(ticket, field, value)

        await self._session.flush()
        await self._session.refresh(ticket)
        return ticket

    async def delete(self, ticket: Ticket) -> None:
        await self._session.delete(ticket)
        await self._session.flush()

    def _build_filters(self, params: TicketListParams) -> list:
        filters = []

        if params.status is not None:
            filters.append(Ticket.status == params.status)

        if params.priority is not None:
            filters.append(Ticket.priority == params.priority)

        if params.search:
            pattern = f"%{params.search.lower()}%"
            filters.append(
                or_(
                    func.lower(Ticket.title).like(pattern),
                    func.lower(Ticket.description).like(pattern),
                )
            )

        return filters

    def _apply_sorting(self, stmt: Select, params: TicketListParams) -> Select:
        sort_by = params.sort_by or TicketSortBy.CREATED_AT
        descending = params.sort_order == SortOrder.DESC

        if sort_by == TicketSortBy.PRIORITY:
            priority_weight = case(
                (Ticket.priority == TicketPriority.HIGH, 3),
                (Ticket.priority == TicketPriority.NORMAL, 2),
                (Ticket.priority == TicketPriority.LOW, 1),
                else_=0,
            )
            order_expr = priority_weight.desc() if descending else priority_weight.asc()
            return stmt.order_by(order_expr, Ticket.created_at.desc())

        order_expr = (
            Ticket.created_at.desc() if descending else Ticket.created_at.asc()
        )
        updated_tiebreaker = (
            Ticket.updated_at.desc() if descending else Ticket.updated_at.asc()
        )
        id_tiebreaker = Ticket.id.desc() if descending else Ticket.id.asc()
        return stmt.order_by(order_expr, updated_tiebreaker, id_tiebreaker)
