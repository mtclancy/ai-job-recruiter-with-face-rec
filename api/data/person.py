import uuid
from sqlalchemy import Column, UUID, String, Boolean
from sqlalchemy.orm import declarative_base
from pgvector.sqlalchemy import Vector

Base = declarative_base()

class Person(Base):
    __tablename__= 'person'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    person_id = Column(UUID(as_uuid=True), primary_key=False, default=uuid.uuid4, index=True)
    name = Column(String(255), nullable=False)
    auto_generated_name = Column(Boolean)
    face_embedding = Column(Vector(128))