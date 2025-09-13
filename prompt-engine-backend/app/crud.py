import os
import openai
from sqlalchemy.orm import Session
from . import models, schemas

# Initialize the OpenAI client
# It automatically reads the OPENAI_API_KEY from your .env file
try:
    client = openai.OpenAI()
except openai.OpenAIError as e:
    print(f"Error initializing OpenAI client: {e}")
    client = None

# In app/crud.py

# ... (imports remain the same) ...

# The OpenAI client initialization can be removed from this file.

# UPDATED: This function is now much simpler.
def create_prompt(db: Session, prompt_data: schemas.PromptCreate):
    """
    Creates a new prompt entry in the database from the provided data.
    """
    db_prompt = models.Prompt(**prompt_data.model_dump())
    
    db.add(db_prompt)
    db.commit()
    db.refresh(db_prompt)
    return db_prompt

# ... (get_prompt and get_prompts functions remain the same) ...

# Keep your get_prompt and get_prompts functions below this
def get_prompt(db: Session, prompt_id: str):
    return db.query(models.Prompt).filter(models.Prompt.id == prompt_id).first()

def get_prompts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Prompt).offset(skip).limit(limit).all()