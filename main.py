from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import shutil
import os
from uuid import UUID

import crud
import schemas
from tables import get_db
from tables import TicketStatus

app = FastAPI(
    title="Flipkart Customer Support Ticketing System",
    description="API for managing tickets, users, roles, categories, priorities, comments, events, and attachments.",
    version="1.0.0"
)

# ------------------------------
# Allow CORS for frontend requests
# ------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------
# LOGIN ENDPOINT
# ------------------------------
@app.post("/login/", response_model=schemas.UserResponse)
def login_user(user_data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = crud.login_user(db, user_data.email, user_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid email or password")
    return user

# ------------------------------
# REGISTER ENDPOINT
# ------------------------------
@app.post("/register/", response_model=schemas.UserResponse)
def register_user(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = crud.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = crud.create_user(db=db, user_data=user_data)
    return user

# ------------------------------
# Users Endpoints
# ------------------------------
@app.post("/users/", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.get("/users/", response_model=List[schemas.UserOut])
def list_users(db: Session = Depends(get_db)):
    return crud.list_users(db)

@app.get("/users/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: UUID, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_id(db, user_id=user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@app.patch("/users/{user_id}", response_model=schemas.UserOut)
def update_user(user_id: UUID, user: schemas.UserUpdate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_id(db, user_id=user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.update_user(db=db, db_user=db_user, updates=user)

# ------------------------------
# Roles Endpoints
# ------------------------------
@app.post("/roles/", response_model=schemas.RoleOut, status_code=status.HTTP_201_CREATED)
def create_role(role: schemas.RoleCreate, db: Session = Depends(get_db)):
    return crud.create_role(db=db, role=role)

@app.get("/roles/", response_model=List[schemas.RoleOut])
def list_roles(db: Session = Depends(get_db)):
    return crud.list_roles(db=db)

# ------------------------------
# Categories Endpoints
# ------------------------------
@app.post("/categories/", response_model=schemas.CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    return crud.create_category(db=db, category=category)

@app.get("/categories/", response_model=List[schemas.CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return crud.list_categories(db=db)

# ------------------------------
# Priorities Endpoints
# ------------------------------
@app.post("/priorities/", response_model=schemas.PriorityOut, status_code=status.HTTP_201_CREATED)
def create_priority(priority: schemas.PriorityCreate, db: Session = Depends(get_db)):
    return crud.create_priority(db=db, priority=priority)

@app.get("/priorities/", response_model=List[schemas.PriorityOut])
def list_priorities(db: Session = Depends(get_db)):
    return crud.list_priorities(db=db)

# ------------------------------
# Tickets Endpoints
# ------------------------------
@app.post("/tickets/", response_model=schemas.TicketOut, status_code=status.HTTP_201_CREATED)
def create_ticket(ticket: schemas.TicketCreate, db: Session = Depends(get_db)):
    return crud.create_ticket(db=db, ticket=ticket)

@app.get("/tickets/", response_model=List[schemas.TicketOut])
def list_tickets(status: TicketStatus = None, db: Session = Depends(get_db)):
    return crud.list_tickets(db=db, status=status)

@app.get("/tickets/{ticket_id}", response_model=schemas.TicketOut)
def get_ticket(ticket_id: UUID, db: Session = Depends(get_db)):
    db_ticket = crud.get_ticket_by_id(db, ticket_id=ticket_id)
    if not db_ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return db_ticket

@app.patch("/tickets/{ticket_id}", response_model=schemas.TicketOut)
def update_ticket(ticket_id: UUID, ticket: schemas.TicketUpdate, db: Session = Depends(get_db)):
    db_ticket = crud.get_ticket_by_id(db, ticket_id=ticket_id)
    if not db_ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return crud.update_ticket(db=db, db_ticket=db_ticket, updates=ticket)

# ------------------------------
# Ticket Comments Endpoints
# ------------------------------
@app.post("/tickets/{ticket_id}/comments/", response_model=schemas.TicketCommentOut, status_code=status.HTTP_201_CREATED)
def add_ticket_comment(ticket_id: UUID, comment: schemas.TicketCommentCreate, db: Session = Depends(get_db)):
    return crud.add_ticket_comment(db=db, comment=comment)

@app.get("/tickets/{ticket_id}/comments/", response_model=List[schemas.TicketCommentOut])
def list_ticket_comments(ticket_id: UUID, db: Session = Depends(get_db)):
    return crud.list_ticket_comments(db=db, ticket_id=ticket_id)

# ------------------------------
# Ticket Events Endpoints
# ------------------------------
@app.post("/tickets/{ticket_id}/events/", response_model=schemas.TicketEventOut, status_code=status.HTTP_201_CREATED)
def add_ticket_event(ticket_id: UUID, event: schemas.TicketEventCreate, db: Session = Depends(get_db)):
    return crud.add_ticket_event(db=db, event=event)

@app.get("/tickets/{ticket_id}/events/", response_model=List[schemas.TicketEventOut])
def list_ticket_events(ticket_id: UUID, db: Session = Depends(get_db)):
    return crud.list_ticket_events(db=db, ticket_id=ticket_id)

# ------------------------------
# Attachments Endpoints
# ------------------------------
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/attachments/", response_model=schemas.AttachmentOut, status_code=status.HTTP_201_CREATED)
def upload_attachment(ticket_id: UUID = None, comment_id: UUID = None, uploaded_by: UUID = None, file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    attachment_data = schemas.AttachmentCreate(
        ticket_id=ticket_id,
        comment_id=comment_id,
        uploaded_by=uploaded_by,
        filename=file.filename,
        file_path=file_path,
        content_type=file.content_type
    )
    return crud.add_attachment(db=db, attachment=attachment_data)

@app.get("/attachments/", response_model=List[schemas.AttachmentOut])
def list_attachments(db: Session = Depends(get_db)):
    return crud.list_attachments(db=db)


# ------------------------------
# Run Server
# ------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
