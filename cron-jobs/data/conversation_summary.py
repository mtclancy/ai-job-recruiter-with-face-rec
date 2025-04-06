import uuid
from sqlalchemy import Column, UUID, String, Boolean, Text, DateTime, func
from sqlalchemy.orm import declarative_base
from pgvector.sqlalchemy import Vector

Base = declarative_base()

class ConversationSummary(Base):
    __tablename__= 'conversation_summary'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    person_id = Column(UUID(as_uuid=True), primary_key=False, default=uuid.uuid4, index=True)
    thread_id = Column(String(255), nullable=False)
    assistant_id = Column(String(255), nullable=False)
    summary_text = Column(Text, nullable=False)
    summary_embedding = Column(Vector(1536))
    created_at = Column(DateTime, server_default=func.now())