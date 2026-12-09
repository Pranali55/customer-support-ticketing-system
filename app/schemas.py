from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal
Priority = Literal["Low", "Medium", "High", "Urgent"]
Status = Literal["Open", "In Progress", "Waiting on Customer", "Resolved", "Closed"]
class TicketCreate(BaseModel):
    subject: str = Field(min_length=4, max_length=180)
    customer_name: str = Field(min_length=2, max_length=100)
    customer_email: EmailStr
    category: str = Field(default="General", max_length=50)
    priority: Priority = "Medium"
    description: str = Field(min_length=10, max_length=10000)
class TicketUpdate(BaseModel):
    status: Status | None = None
    priority: Priority | None = None
    assigned_to: str | None = Field(default=None, max_length=100)
    category: str | None = Field(default=None, max_length=50)
class CommentCreate(BaseModel):
    author: str = Field(default="Support Agent", min_length=2, max_length=100)
    message: str = Field(min_length=2, max_length=5000)
