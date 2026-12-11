
from backend.database import engine
from backend.models import User

User.__table__.create(bind=engine, checkfirst=True)

print("Users table created successfully.")
