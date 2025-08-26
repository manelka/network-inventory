from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class AuditLogResponse(BaseModel):
    id: int
    action: str
    resource_type: str
    resource_id: Optional[int]
    resource_name: Optional[str]
    username: str
    user_ip: Optional[str]
    old_values: Optional[str]
    new_values: Optional[str]
    description: Optional[str]
    timestamp: datetime

    class Config:
        orm_mode = True

class AuditLogCreate(BaseModel):
    action: str = Field(..., max_length=100, description="Action performed")
    resource_type: str = Field(..., max_length=50, description="Type of resource")
    resource_id: Optional[int] = Field(None, description="ID of affected resource")
    resource_name: Optional[str] = Field(None, max_length=255, description="Name of affected resource")
    user_ip: Optional[str] = Field(None, max_length=45, description="User IP address")
    old_values: Optional[str] = Field(None, description="Old values (JSON)")
    new_values: Optional[str] = Field(None, description="New values (JSON)")
    description: Optional[str] = Field(None, description="Action description")