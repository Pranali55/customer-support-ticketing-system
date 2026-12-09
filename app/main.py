from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import func
from app.config import BASE_DIR
from app.database import Base, engine, get_db
from app.models import Ticket, TicketComment
from app.schemas import TicketCreate, TicketUpdate, CommentCreate
from app.services import create_ticket, update_ticket, add_comment, search_tickets

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Customer Support Ticketing System", version="1.0.0",
              description="Manage customer support requests, priorities, assignments and conversations.")
app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")

@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    stats = {s: db.query(func.count(Ticket.id)).filter(Ticket.status == s).scalar() or 0
             for s in ["Open", "In Progress", "Waiting on Customer", "Resolved", "Closed"]}
    recent = db.query(Ticket).order_by(Ticket.updated_at.desc()).limit(8).all()
    return templates.TemplateResponse("index.html", {"request": request, "stats": stats, "recent": recent})

@app.post("/api/tickets", status_code=201)
def api_create_ticket(payload: TicketCreate, db: Session = Depends(get_db)):
    return serialize(create_ticket(db, payload))

@app.get("/api/tickets")
def api_list_tickets(q: str | None = None, status: str | None = None,
                     priority: str | None = None, category: str | None = None,
                     db: Session = Depends(get_db)):
    return [serialize(t) for t in search_tickets(db, q, status, priority, category)]

@app.get("/api/tickets/{ticket_id}")
def api_get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).options(selectinload(Ticket.comments)).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    result = serialize(ticket)
    result["description"] = ticket.description
    result["comments"] = [serialize_comment(c) for c in ticket.comments]
    return result

@app.patch("/api/tickets/{ticket_id}")
def api_update_ticket(ticket_id: int, payload: TicketUpdate, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    return serialize(update_ticket(db, ticket, payload))

@app.post("/api/tickets/{ticket_id}/comments", status_code=201)
def api_add_comment(ticket_id: int, payload: CommentCreate, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    comment = add_comment(db, ticket, payload)
    return serialize_comment(comment)

@app.delete("/api/tickets/{ticket_id}", status_code=204)
def api_delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    db.delete(ticket)
    db.commit()
    return None

@app.get("/api/health")
def health():
    return {"status": "ok"}

def serialize(t: Ticket):
    return {"id": t.id, "subject": t.subject, "customer_name": t.customer_name,
        "customer_email": t.customer_email, "category": t.category, "priority": t.priority,
        "status": t.status, "assigned_to": t.assigned_to, "created_at": t.created_at.isoformat(),
        "updated_at": t.updated_at.isoformat()}

def serialize_comment(c: TicketComment):
    return {"id": c.id, "author": c.author, "message": c.message, "created_at": c.created_at.isoformat()}
