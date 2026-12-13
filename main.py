import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
from database import Base, make_engine
from routers import auth, transactions

load_dotenv()


def create_app(database_url=None, secret_key=None):
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        url = database_url or os.getenv('DATABASE_URL')
        secret = secret_key or os.getenv('SECRET_KEY')
        if not url:
            raise RuntimeError('Set DATABASE_URL before starting the API.')
        if database_url is None and make_url(url).get_backend_name() not in ('postgres', 'postgresql'):
            raise RuntimeError('DATABASE_URL must point to PostgreSQL.')
        if not secret or len(secret.encode()) < 32:
            raise RuntimeError('Set a random SECRET_KEY with at least 32 bytes.')
        engine = make_engine(url)
        try:
            Base.metadata.create_all(bind=engine)
            app.state.session_factory = sessionmaker(bind=engine)
            app.state.secret_key = secret
            yield
        finally:
            engine.dispose()

    app = FastAPI(title='Expense Tracker API', lifespan=lifespan)
    app.include_router(auth.router)
    app.include_router(transactions.router)
    return app


app = create_app()
