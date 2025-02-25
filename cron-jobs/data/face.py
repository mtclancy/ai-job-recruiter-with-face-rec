import uuid
from sqlalchemy import Column, UUID, String
from sqlalchemy.orm import declarative_base
from pgvector.sqlalchemy import Vector

Base = declarative_base()

class Face(Base):
    __tablename__ = 'face'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    face_embedding = Column(Vector(128))
