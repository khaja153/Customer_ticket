# create_tables.py
from tables import Base, engine

# Create all tables
Base.metadata.create_all(bind=engine)

print("✅ All ORM tables created successfully!")
