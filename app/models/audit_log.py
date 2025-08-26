from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    
    # Action details
    action = Column(String(100), nullable=False)  # CREATE, UPDATE, DELETE, PING, etc.
    resource_type = Column(String(50), nullable=False)  # device, user, etc.
    resource_id = Column(Integer, nullable=True)  # ID of the affected resource
    resource_name = Column(String(255), nullable=True)  # Name/hostname for easy identification
    
    # User information
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    username = Column(String(100), nullable=False)  # Store username for historical reference
    user_ip = Column(String(45), nullable=True)  # IP address of the user performing action
    
    # Change details
    old_values = Column(Text, nullable=True)  # JSON string of old values
    new_values = Column(Text, nullable=True)  # JSON string of new values
    description = Column(Text, nullable=True)  # Human readable description
    
    # Timestamp
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog(action='{self.action}', resource='{self.resource_type}:{self.resource_name}', user='{self.username}')>"