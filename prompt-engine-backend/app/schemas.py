from pydantic import BaseModel, ConfigDict, Field, model_validator
from uuid import UUID
from datetime import datetime
from typing import Optional

# Base schema with all the new fields from your template (for DB/storage endpoints)
class PromptBase(BaseModel):
    goal: str
    additional_context: Optional[str] = None
    audience: Optional[str] = None
    key_points: Optional[str] = None
    style: Optional[str] = None
    format: Optional[str] = None
    # The following fields are used by create/save endpoints
    title: Optional[str] = None
    role_persona: Optional[str] = None
    task: Optional[str] = None
    context: Optional[str] = None
    target_audience: Optional[str] = None
    expected_outcome: Optional[str] = None
    tone: Optional[str] = None
    constraints: Optional[str] = None
    is_public: bool = False


# Request schema for the generate-only endpoint; accepts both old and frontend field names
class PromptGenerateRequest(BaseModel):
    goal: str
    additional_context: Optional[str] = None
    audience: Optional[str] = None
    key_points: Optional[str] = None
    style: Optional[str] = None
    format: Optional[str] = None

    @model_validator(mode="before")
    def _accept_frontend_aliases(cls, data):
        if isinstance(data, dict):
            # Map frontend field names to the expected ones if missing
            if "goal" not in data and "task" in data:
                data["goal"] = data["task"]
            if "additional_context" not in data and "context" in data:
                data["additional_context"] = data["context"]
            if "audience" not in data and "target_audience" in data:
                data["audience"] = data["target_audience"]
            if "key_points" not in data and "expected_outcome" in data:
                data["key_points"] = data["expected_outcome"]
        return data

# Schema for creating a new prompt
class PromptCreate(PromptBase):
    # Retained for compatibility with any existing imports (not used by endpoint)
    final_instruction: str


# Create/save request schema aligned to DB fields
class PromptCreateRequest(BaseModel):
    title: Optional[str] = None
    role_persona: Optional[str] = None
    task: str
    context: Optional[str] = None
    target_audience: Optional[str] = None
    expected_outcome: Optional[str] = None
    style: Optional[str] = None
    tone: Optional[str] = None
    constraints: Optional[str] = None
    final_instruction: str = Field(..., validation_alias="prompt_text")
    is_public: bool = False

    @model_validator(mode="before")
    def _accept_frontend_aliases(cls, data):
        if isinstance(data, dict):
            if "title" not in data and "headline" in data:
                data["title"] = data["headline"]
        return data

# Schema for returning a prompt to the client (matches DB fields)
class Prompt(BaseModel):
    id: UUID
    title: Optional[str] = None
    role_persona: Optional[str] = None
    task: str
    context: Optional[str] = None
    target_audience: Optional[str] = None
    expected_outcome: Optional[str] = None
    style: Optional[str] = None
    tone: Optional[str] = None
    constraints: Optional[str] = None
    final_instruction: str
    is_public: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# Schema for the response from the generate-only endpoint
class PromptGenerated(BaseModel):
    enhanced_prompt_text: str