import uuid
from sqlalchemy import Column, UUID
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class HiringAdmin(Base):
    __tablename__= 'hiring_admin'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    person_id = Column(UUID(as_uuid=True), primary_key=False, default=uuid.uuid4, index=True)