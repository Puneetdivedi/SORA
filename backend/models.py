from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NoteCreate(BaseModel):
    content: str

class Note(BaseModel):
    id: int
    content: str
    created_at: datetime

class ReminderCreate(BaseModel):
    message: str
    remind_at: datetime

class Reminder(BaseModel):
    id: int
    message: str
    remind_at: datetime
    created_at: datetime

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[list] = None
    conversation_id: Optional[str] = None

class DailyPlan(BaseModel):
    id: int
    task: str
    completed: bool
    created_at: datetime

class DailyPlanCreate(BaseModel):
    task: str
