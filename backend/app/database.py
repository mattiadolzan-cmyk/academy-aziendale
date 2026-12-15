from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .config import url

engine = create_engine(url, pool_pre_ping=True, hide_parameters=True)
Session = sessionmaker(engine, expire_on_commit=False)

def connection():
    with Session() as db:
        try:
            yield db
        except Exception:
            db.rollback()
            raise