from sqlalchemy import Column, String, JSON
from app.db.database import Base

class Job(Base):
    __tablename__ = "jobs"

    job_id = Column(String, primary_key=True, index=True)
    status = Column(String)
    filename = Column(String)
    result = Column(JSON)
