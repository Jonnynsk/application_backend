from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.repositories.ticket_repository import TicketRepository
from app.services.ticket_service import TicketService


async def get_ticket_service(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> TicketService:
    return TicketService(TicketRepository(session))
