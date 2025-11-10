step1    tables.py for connection with database and creation of tables
step2    create_tables.py for checking tables are created 
step3    then we have created crud.py means functions for the database(tables.py)
How These Three Files Work Together

tables.py → defines structure of your database.

crud.py → defines how to perform operations on those tables.

schemas.py → defines how data is validated and returned to the frontend.

Workflow Example:

Customer submits a new ticket via frontend.

FastAPI endpoint receives request → validates with TicketCreate schema.

Backend calls crud.create_ticket() → ticket saved in PostgreSQL.

API returns ticket data → formatted with TicketOut schema → JSON sent to frontend.

1️⃣ main.py
   ↓
   Receives API request to create a new user
   ↓
2️⃣ schemas.py
   Validates and parses incoming request data (Pydantic UserCreate model)
   ↓
3️⃣ crud.py
   Uses SQLAlchemy to insert the new user into the DB
   ↓
4️⃣ tables.py
   Provides the engine, models (User, Role, etc.), and DB session
   ↓
5️⃣ PostgreSQL
   Actually stores the data in the tables


Registered API Endpoints:
===================================
POST            /login/
POST            /register/
POST            /users/
GET             /users/
GET             /users/{user_id}
PATCH           /users/{user_id}
POST            /roles/
GET             /roles/
POST            /categories/
GET             /categories/
POST            /priorities/
GET             /priorities/
POST            /tickets/
GET             /tickets/
GET             /tickets/{ticket_id}
PATCH           /tickets/{ticket_id}
POST            /tickets/{ticket_id}/comments/
GET             /tickets/{ticket_id}/comments/
POST            /tickets/{ticket_id}/events/
GET             /tickets/{ticket_id}/events/
POST            /attachments/
GET             /attachments/
(kenv) PS C:\Users\skkha\OneDrive\Desktop\fk> 