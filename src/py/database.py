from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import settings


engine = create_engine(
    url=settings.DATABASE_URL_psycopg,
    echo=True,
)

session = sessionmaker(engine)

