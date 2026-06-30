from enum import Enum


class TicketStatus(str, Enum):
    NEW = "new"
    IN_PROGRESS = "in progress"
    DONE = "done"


class TicketPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"


class TicketSortBy(str, Enum):
    CREATED_AT = "created_at"
    PRIORITY = "priority"


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"
