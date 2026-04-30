

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-50b9042f4e2e4d338bc98d1d1e3ca7f3-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzc1Mjc1MTQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWRkY2U1LTViMDEtN2IwYy1hYWY5LTkyYWE1NmQwYjQ3NCJdfSwicnciOnsibnMiOlsiMDE5ZGRjZTUtNWIwMS03YjBjLWFhZjktOTJhYTU2ZDBiNDc0Il19fSwicmlkIjoiNDMwMjdmMzItZDYxYi00NTg1LWEzNWEtMzhmNTM0Mzg2NjhiIn0.8PPGxUfSHTGbfNxxtZdfXypK04u6QLfuliUDzOxMOz_MylJM1C4t9R3Dpi1vwh1r6Teis_7B2RntHs-77ps2BQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

