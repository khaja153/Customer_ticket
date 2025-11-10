# crud.py
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime
from fastapi import HTTPException, status
from passlib.context import CryptContext

import tables
import schemas

# Password hashing setup
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ------------------------------
# Utility functions
# ------------------------------

def hash_password(password: str) -> str:
    """Hashes the given password using bcrypt."""
    if len(password) > 72:
        password = password[:72]  # bcrypt max limit
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# ------------------------------
# USERS CRUD
# ------------------------------

def create_user(*, db: Session, user: schemas.UserCreate):
    """Create a new user record."""
    hashed_password = hash_password(user.password)
    db_user = tables.User(
        name=user.name,
        email=user.email,
        password_hash=hashed_password,
        phone=user.phone,
        role_id=user.role_id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_email(db: Session, email: str):
    """Fetch user by email."""
    return db.query(tables.User).filter(tables.User.email == email).first()


def get_user_by_id(db: Session, user_id: UUID):
    return db.query(tables.User).filter(tables.User.id == user_id).first()


def list_users(db: Session):
    return db.query(tables.User).all()


def update_user(*, db: Session, db_user: tables.User, updates: schemas.UserUpdate):
    for key, value in updates.dict(exclude_unset=True).items():
        setattr(db_user, key, value)
    db.commit()
    db.refresh(db_user)
    return db_user


def login_user(db: Session, email: str, password: str):
    """Authenticate a user by email and password."""
    user = get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect password")

    return user

# ------------------------------
# ROLES CRUD
# ------------------------------

def create_role(*, db: Session, role: schemas.RoleCreate):
    db_role = tables.Role(name=role.name, description=role.description)
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role


def list_roles(*, db: Session):
    return db.query(tables.Role).all()

# ------------------------------
# CATEGORIES CRUD
# ------------------------------

def create_category(*, db: Session, category: schemas.CategoryCreate):
    db_category = tables.Category(name=category.name, description=category.description)
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category


def list_categories(*, db: Session):
    return db.query(tables.Category).all()

# ------------------------------
# PRIORITIES CRUD
# ------------------------------

def create_priority(*, db: Session, priority: schemas.PriorityCreate):
    db_priority = tables.Priority(name=priority.name, level=priority.level)
    db.add(db_priority)
    db.commit()
    db.refresh(db_priority)
    return db_priority


def list_priorities(*, db: Session):
    return db.query(tables.Priority).all()

# ------------------------------
# TICKETS CRUD
# ------------------------------

def create_ticket(*, db: Session, ticket: schemas.TicketCreate):
    db_ticket = tables.Ticket(
        title=ticket.title,
        description=ticket.description,
        status=ticket.status,
        created_by=ticket.created_by,
        assigned_to=ticket.assigned_to,
        category_id=ticket.category_id,
        priority_id=ticket.priority_id
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket


def get_ticket_by_id(db: Session, ticket_id: UUID):
    return db.query(tables.Ticket).filter(tables.Ticket.id == ticket_id).first()


def list_tickets(*, db: Session, status=None):
    query = db.query(tables.Ticket)
    if status:
        query = query.filter(tables.Ticket.status == status)
    return query.all()


def update_ticket(*, db: Session, db_ticket: tables.Ticket, updates: schemas.TicketUpdate):
    for key, value in updates.dict(exclude_unset=True).items():
        setattr(db_ticket, key, value)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

# ------------------------------
# COMMENTS CRUD
# ------------------------------

def add_ticket_comment(*, db: Session, comment: schemas.TicketCommentCreate):
    db_comment = tables.TicketComment(
        ticket_id=comment.ticket_id,
        commented_by=comment.commented_by,
        comment_text=comment.comment_text
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


def list_ticket_comments(*, db: Session, ticket_id: UUID):
    return db.query(tables.TicketComment).filter(tables.TicketComment.ticket_id == ticket_id).all()

# ------------------------------
# EVENTS CRUD
# ------------------------------

def add_ticket_event(*, db: Session, event: schemas.TicketEventCreate):
    db_event = tables.TicketEvent(
        ticket_id=event.ticket_id,
        event_type=event.event_type,
        description=event.description,
        performed_by=event.performed_by
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event


def list_ticket_events(*, db: Session, ticket_id: UUID):
    return db.query(tables.TicketEvent).filter(tables.TicketEvent.ticket_id == ticket_id).all()

# ------------------------------
# ATTACHMENTS CRUD
# ------------------------------

def add_attachment(*, db: Session, attachment: schemas.AttachmentCreate):
    db_attachment = tables.Attachment(
        ticket_id=attachment.ticket_id,
        comment_id=attachment.comment_id,
        uploaded_by=attachment.uploaded_by,
        filename=attachment.filename,
        file_path=attachment.file_path,
        content_type=attachment.content_type
    )
    db.add(db_attachment)
    db.commit()
    db.refresh(db_attachment)
    return db_attachment


def list_attachments(*, db: Session):
    return db.query(tables.Attachment).all()
