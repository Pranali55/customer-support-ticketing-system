from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models import Ticket, TicketComment
from app.schemas import TicketCreate, TicketUpdate, CommentCreate

def create_ticket(db: Session, payload: TicketCreate) -> Ticket:
    ticket = Ticket(**payload.model_dump())
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

def update_ticket(db: Session, ticket: Ticket, payload: TicketUpdate) -> Ticket:
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(ticket, key, value)
    db.commit()
    db.refresh(ticket)
    return ticket

def add_comment(db: Session, ticket: Ticket, payload: CommentCreate) -> TicketComment:
    comment = TicketComment(ticket_id=ticket.id, **payload.model_dump())
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

def search_tickets(db: Session, q: str | None = None, status: str | None = None,
                   priority: str | None = None, category: str | None = None):
    query = db.query(Ticket)
    if q:
        term = f"%{q.strip()}%"
        query = query.filter(or_(Ticket.subject.ilike(term), Ticket.customer_name.ilike(term),
                                 Ticket.customer_email.ilike(term), Ticket.description.ilike(term)))
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
    if category:
        query = query.filter(Ticket.category == category)
    return query.order_by(Ticket.updated_at.desc()).limit(300).all()
