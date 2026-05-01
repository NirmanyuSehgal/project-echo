import traceback
from app.db.database import SessionLocal, Base, engine
from app.models.user import User
from app.core.security import get_password_hash

def run_test():
    try:
        # ensure tables
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        hashed_password = get_password_hash("Password123!")
        new_user = User(email="testscript@example.com", hashed_password=hashed_password)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        print("Success! user created:", new_user.id)
    except Exception as e:
        print("ERROR:", str(e))
        traceback.print_exc()

if __name__ == "__main__":
    run_test()
