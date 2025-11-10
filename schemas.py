from pydantic import BaseModel, EmailStr
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from enum import Enum


# ------------------------------
# ENUMS
# ------------------------------
class TicketStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"


# ------------------------------
# USER SCHEMAS
# ------------------------------

class UserBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    role_id: Optional[UUID] = None


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    role_id: Optional[UUID] = None
    password: Optional[str] = None


class UserOut(UserBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class UserResponse(UserOut):
    """Used in /login and /register responses"""
    pass


# ------------------------------
# ROLE SCHEMAS
# ------------------------------

class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None


class RoleCreate(RoleBase):
    pass


class RoleOut(RoleBase):
    id: UUID

    class Config:
        from_attributes = True


# ------------------------------
# CATEGORY SCHEMAS
# ------------------------------

class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryOut(CategoryBase):
    id: UUID

    class Config:
        from_attributes = True


# ------------------------------
# PRIORITY SCHEMAS
# ------------------------------

class PriorityBase(BaseModel):
    name: str
    level: int


class PriorityCreate(PriorityBase):
    pass


class PriorityOut(PriorityBase):
    id: UUID

    class Config:
        from_attributes = True


# ------------------------------
# TICKET SCHEMAS
# ------------------------------

class TicketBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: TicketStatus = TicketStatus.open
    created_by: UUID
    assigned_to: Optional[UUID] = None
    category_id: Optional[UUID] = None
    priority_id: Optional[UUID] = None


# class TicketCreate(TicketBase):
#     pass
class TicketCreate(TicketBase):
    customer_id: UUID  # 👈 include this for ticket creation


class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TicketStatus] = None
    assigned_to: Optional[UUID] = None
    category_id: Optional[UUID] = None
    priority_id: Optional[UUID] = None


# class TicketOut(TicketBase):
#     id: UUID
#     created_at: datetime

#     class Config:
#         from_attributes = True


class TicketOut(TicketBase):
    id: UUID
    created_at: datetime

    class Config:
        orm_mode = True

class TicketResponse(TicketBase):
    id: UUID
    reference: Optional[str] = None
    customer_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True

# ------------------------------
# COMMENT SCHEMAS
# ------------------------------

class TicketCommentBase(BaseModel):
    ticket_id: UUID
    commented_by: UUID
    comment_text: str


class TicketCommentCreate(TicketCommentBase):
    pass


# class TicketCommentOut(TicketCommentBase):
#     id: UUID
#     created_at: datetime

#     class Config:
#         from_attributes = True
lass TicketCommentOut(TicketCommentBase):
    id: UUID
    created_at: datetime

    class Config:
        orm_mode = True

# ------------------------------
# EVENT SCHEMAS
# ------------------------------

class TicketEventBase(BaseModel):
    ticket_id: UUID
    event_type: str
    description: Optional[str] = None
    performed_by: UUID


class TicketEventCreate(TicketEventBase):
    pass


# class TicketEventOut(TicketEventBase):
#     id: UUID
#     created_at: datetime

#     class Config:
#         from_attributes = True
class TicketEventOut(TicketEventBase):
    id: UUID
    created_at: datetime

    class Config:
        orm_mode = True



# ------------------------------
# ATTACHMENT SCHEMAS
# ------------------------------

class AttachmentBase(BaseModel):
    ticket_id: Optional[UUID] = None
    comment_id: Optional[UUID] = None
    uploaded_by: Optional[UUID] = None
    filename: str
    file_path: str
    content_type: Optional[str] = None


class AttachmentCreate(AttachmentBase):
    pass


# class AttachmentOut(AttachmentBase):
#     id: UUID
#     uploaded_at: datetime

#     class Config:
#         from_attributes = True
class AttachmentOut(AttachmentBase):
    id: UUID
    uploaded_at: datetime

    class Config:
        orm_mode = True

