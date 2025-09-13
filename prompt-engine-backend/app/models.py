# In app/models.py
from sqlalchemy import Column, String, Text, TIMESTAMP, Boolean
from sqlalchemy.dialects.postgresql import UUID
import uuid
from .database import Base

class Prompt(Base):
    __tablename__ = "prompts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # New Structured Fields
    title = Column(String(255), nullable=True)
    role_persona = Column(Text)
    task = Column(Text, nullable=False)
    context = Column(Text)
    target_audience = Column(Text)
    expected_outcome = Column(Text)
    style = Column(String(255))
    tone = Column(String(255))
    constraints = Column(Text)
    final_instruction = Column(Text) # The final, compiled prompt
    
    # Meta and Control Fields
    is_public = Column(Boolean, default=False, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default='now()', nullable=False)
    updated_at = Column(TIMESTAMP(timezone=True), server_default='now()', onupdate='now()', nullable=False)