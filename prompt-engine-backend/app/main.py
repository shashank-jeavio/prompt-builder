# 1. All imports go at the very top
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from fastapi.middleware.cors import CORSMiddleware
import os
import openai

from . import crud, models, schemas
from .database import engine, get_db

# This can be here, but it's often better handled by Alembic alone
# models.Base.metadata.create_all(bind=engine)

# 2. Create the FastAPI application instance
app = FastAPI(
    title="Prompt Engine API",
    description="API for creating, managing, and sharing prompts.",
    version="1.0.0"
)

# 3. Add middleware
origins = [
    "http://localhost:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Initialize clients (like OpenAI)
try:
    client = openai.OpenAI()
except openai.OpenAIError as e:
    print(f"Error initializing OpenAI client: {e}")
    client = None

# 5. Define all your API endpoints
@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to the Prompt Engine API!"}


# In app/main.py

# ... (keep all other code and imports) ...

@app.post("/api/v1/prompts/generate-only/", response_model=schemas.PromptGenerated, tags=["Prompts"])
def handle_generate_prompt_text(prompt_details: schemas.PromptGenerateRequest):
    if not client:
        raise HTTPException(status_code=500, detail="OpenAI client not initialized")
    
    system_prompt = (
        "You are a world-class prompt engineering assistant. Your role is to take a user's high-level goal "
        "and transform it into a detailed, structured, and highly effective prompt for a large language model. "
        "You must follow the provided template precisely. The final output should be ONLY the generated prompt "
        "text, formatted in markdown, without any extra conversation."
    )
    
    # UPDATED: Added a new "Step-by-Step Breakdown" instruction
    user_prompt_template = f"""
Please generate a detailed prompt based on the following template and user-provided details.

---
### **[ROLE]**
**Act as:** An expert in [Specify the expert role, e.g., marketing, software development, data analysis].

### **[TASK]**
**Your primary task is to:** {prompt_details.goal}

### **[CONTEXT]**
**Background Information:** {prompt_details.additional_context or 'No additional context provided.'}
**Target Audience:** The final output should be tailored for an audience of **{prompt_details.audience or 'a general audience'}**.

### **[INSTRUCTIONS]**
**Key Points to Cover:**
- {prompt_details.key_points or 'Address the main goal thoroughly.'}
- Ensure the response is comprehensive and covers all aspects of the goal.
- Use clear and concise language.

**Step-by-Step Breakdown:**
- Deconstruct the main task into a series of smaller, sequential steps (Step 1, Step 2, Step 3, etc.) that the language model should follow to achieve the goal.
- This plan should be logical and easy to follow.

**Style and Tone:**
- The desired style is: **{prompt_details.style or 'professional and informative'}**.

### **[FORMAT]**
**Required Output Format:**
- Structure the response as: **{prompt_details.format or 'a well-structured document with clear headings'}**.
- Use markdown for formatting (headings, lists, bolding).

### **[EXCLUSIONS]**
**What to Avoid:**
- Do not include any conversational filler (e.g., "Certainly, here is your prompt...").
- Do not ask clarifying questions.
- Avoid overly technical jargon unless the target audience is specified as technical.
---
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt_template},
            ],
            temperature=0.7,
        )
        enhanced_text = response.choices[0].message.content.strip()
        return schemas.PromptGenerated(enhanced_prompt_text=enhanced_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OpenAI API error: {e}")

# ... (the rest of your main.py file remains the same) ...


@app.post("/api/v1/prompts/", response_model=schemas.Prompt, tags=["Prompts"])
def handle_create_prompt(prompt: schemas.PromptCreateRequest, db: Session = Depends(get_db)):
    return crud.create_prompt(db=db, prompt_data=prompt)


@app.get("/api/v1/prompts/", response_model=List[schemas.Prompt], tags=["Prompts"])
def handle_get_prompts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    prompts = crud.get_prompts(db, skip=skip, limit=limit)
    return prompts


@app.get("/api/v1/prompts/{prompt_id}", response_model=schemas.Prompt, tags=["Prompts"])
def handle_get_prompt(prompt_id: str, db: Session = Depends(get_db)):
    db_prompt = crud.get_prompt(db, prompt_id=str(prompt_id))
    if db_prompt is None:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return db_prompt