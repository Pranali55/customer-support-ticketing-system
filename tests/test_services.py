import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base
from app.schemas import TicketCreate, TicketUpdate, CommentCreate
from app.services import create_ticket, update_ticket, add_comment, search_tickets

@pytest.fixture
def db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()
    Base.metadata.drop_all(engine)

def sample():
    return TicketCreate(subject="Cannot access account", customer_name="Asha Patil",
        customer_email="asha@example.com", category="Account", priority="High",
        description="Customer cannot sign in after password reset.")

def test_create_ticket(db):
    t = create_ticket(db, sample())
    assert t.id == 1
    assert t.status == "Open"
    assert t.priority == "High"

def test_update_ticket(db):
    t = create_ticket(db, sample())
    updated = update_ticket(db, t, TicketUpdate(status="In Progress", assigned_to="Agent A"))
    assert updated.status == "In Progress"
    assert updated.assigned_to == "Agent A"

def test_comment_and_search(db):
    t = create_ticket(db, sample())
    add_comment(db, t, CommentCreate(message="We are investigating this issue."))
    assert len(t.comments) == 1
    assert len(search_tickets(db, q="Asha")) == 1
    assert len(search_tickets(db, status="Closed")) == 0
