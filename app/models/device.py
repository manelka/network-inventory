from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.sql import func
from app.core.database import Base

class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    hostname = Column(String(255), unique=True, index=True, nullable=False)
    ip_address = Column(String(45), unique=True, index=True, nullable=False)  # Supports IPv4 and IPv6
    device_type = Column(String(100), nullable=False)  # router, switch, firewall, etc.
    vendor = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)
    os_version = Column(String(100), nullable=True)
    location = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    
    # Network reachability status
    is_reachable = Column(Boolean, default=False)
    last_ping_time = Column(DateTime(timezone=True), nullable=True)
    ping_response_time = Column(String(50), nullable=True)  # Store as string with units
    
    # Management
    management_port = Column(Integer, default=22)  # SSH, SNMP, etc.
    snmp_community = Column(String(100), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    def __repr__(self):
        return f"<Device(hostname='{self.hostname}', ip='{self.ip_address}', reachable={self.is_reachable})>"