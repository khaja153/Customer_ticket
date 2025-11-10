# tables.py
from sqlalchemy import (
    create_engine, Column, String, Integer, ForeignKey, Boolean, TIMESTAMP, Text, Enum, Sequence, event
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import declarative_base, relationship
import enum
import uuid
from datetime import datetime

# ------------------------------
# Database connection
# ------------------------------
DATABASE_URL = "paste database name and password"
engine = create_engine(DATABASE_URL, echo=True)
Base = declarative_base()

# ------------------------------
# Enum for Ticket Status
# ------------------------------
class TicketStatus(enum.Enum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"
    closed = "closed"
    reopened = "reopened"

# ------------------------------
# Helper function for timestamps
# ------------------------------
def now():
    return datetime.utcnow()

# ------------------------------
# 1) Roles Table
# ------------------------------
class Role(Base):
    __tablename__ = "roles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    created_at = Column(TIMESTAMP, nullable=False, default=now)

# ------------------------------
# 2) Users Table
# ------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id"))
    phone = Column(String(30))
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(TIMESTAMP, default=now)
    updated_at = Column(TIMESTAMP, default=now)

# Automatically update `updated_at` on row update
@event.listens_for(User, 'before_update')
def update_user_timestamp(mapper, connection, target):
    target.updated_at = now()

# ------------------------------
# 3) Categories Table
# ------------------------------
class Category(Base):
    __tablename__ = "categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    created_at = Column(TIMESTAMP, default=now)

# ------------------------------
# 4) Priorities Table
# ------------------------------
class Priority(Base):
    __tablename__ = "priorities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), unique=True, nullable=False)
    level = Column(Integer, nullable=False)
    created_at = Column(TIMESTAMP, default=now)

# ------------------------------
# 5) Tickets Table
# ------------------------------
ticket_ref_seq = Sequence("ticket_ref_seq", start=1)

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reference = Column(String(40), unique=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    assigned_agent_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id"))
    priority_id = Column(UUID(as_uuid=True), ForeignKey("priorities.id"))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    status = Column(Enum(TicketStatus), nullable=False, default=TicketStatus.open)
    sla_due_at = Column(TIMESTAMP)
    extra_data = Column(JSONB, default={})
    created_at = Column(TIMESTAMP, default=now)
    updated_at = Column(TIMESTAMP, default=now)
    resolved_at = Column(TIMESTAMP)
    closed_at = Column(TIMESTAMP)

# Trigger updated_at for tickets
@event.listens_for(Ticket, 'before_update')
def update_ticket_timestamp(mapper, connection, target):
    target.updated_at = now()

# Auto-generate ticket reference
@event.listens_for(Ticket, 'before_insert')
def generate_ticket_reference(mapper, connection, target):
    if not target.reference:
        seq_val = connection.execute(ticket_ref_seq)
        year = datetime.utcnow().year
        target.reference = f"FK-{year}-{seq_val:06d}"

# ------------------------------
# 6) Ticket Events Table
# ------------------------------
class TicketEvent(Base):
    __tablename__ = "ticket_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id"), nullable=False)
    event_type = Column(String(100), nullable=False)
    from_value = Column(Text)
    to_value = Column(Text)
    performed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    note = Column(Text)
    created_at = Column(TIMESTAMP, default=now)

# ------------------------------
# 7) Ticket Comments Table
# ------------------------------
class TicketComment(Base):
    __tablename__ = "ticket_comments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id"), nullable=False)
    author_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    body = Column(Text, nullable=False)
    is_internal = Column(Boolean, default=False, nullable=False)
    created_at = Column(TIMESTAMP, default=now)

# ------------------------------
# 8) Attachments Table
# ------------------------------
class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id"))
    comment_id = Column(UUID(as_uuid=True), ForeignKey("ticket_comments.id"))
    filename = Column(String(512), nullable=False)
    file_path = Column(String(1024), nullable=False)
    content_type = Column(String(100))
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    uploaded_at = Column(TIMESTAMP, default=now)


"""Why:

This file allows your API routes to access the database easily.

Using get_db() ensures safe session handling and avoids connection leaks."""

from sqlalchemy.orm import sessionmaker
from tables import engine

# Create a configured "Session" class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


