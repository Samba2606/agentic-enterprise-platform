
from backend.database import engine, Base
from backend import models

def init_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("PostgreSQL tables recreated successfully!")

if __name__ == "__main__":
    init_db()
