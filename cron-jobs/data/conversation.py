import uuid
from sqlalchemy import Column, UUID, String, Boolean, DateTime, func
from sqlalchemy.orm import declarative_base
from pgvector.sqlalchemy import Vector

Base = declarative_base()

class Conversation(Base):
    __tablename__= 'conversations'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    person_id = Column(UUID(as_uuid=True), primary_key=False, default=uuid.uuid4, index=True)
    thread_id = Column(String(255), nullable=False)
    assistant_id = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())