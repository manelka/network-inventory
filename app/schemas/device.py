from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
import ipaddress

class DeviceBase(BaseModel):
    hostname: str = Field(..., min_length=1, max_length=255, description="Device hostname")
    ip_address: str = Field(..., description="Device IP address (IPv4 or IPv6)")
    device_type: str = Field(..., min_length=1, max_length=100, description="Device type (router, switch, firewall, etc.)")
    vendor: Optional[str] = Field(None, max_length=100, description="Device vendor")
    model: Optional[str] = Field(None, max_length=100, description="Device model")
    os_version: Optional[str] = Field(None, max_length=100, description="Operating system version")
    location: Optional[str] = Field(None, max_length=255, description="Physical location")
    description: Optional[str] = Field(None, description="Device description")
    management_port: Optional[int] = Field(22, ge=1, le=65535, description="Management port")
    snmp_community: Optional[str] = Field(None, max_length=100, description="SNMP community string")

    @validator('ip_address')
    def validate_ip_address(cls, v):
        try:
            ipaddress.ip_address(v)
            return v
        except ValueError:
            raise ValueError('Invalid IP address format')

    @validator('hostname')
    def validate_hostname(cls, v):
        if not v or not v.strip():
            raise ValueError('Hostname cannot be empty')
        return v.strip()

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    hostname: Optional[str] = Field(None, min_length=1, max_length=255)
    ip_address: Optional[str] = Field(None)
    device_type: Optional[str] = Field(None, min_length=1, max_length=100)
    vendor: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    os_version: Optional[str] = Field(None, max_length=100)
    location: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None)
    management_port: Optional[int] = Field(None, ge=1, le=65535)
    snmp_community: Optional[str] = Field(None, max_length=100)

    @validator('ip_address')
    def validate_ip_address(cls, v):
        if v is not None:
            try:
                ipaddress.ip_address(v)
                return v
            except ValueError:
                raise ValueError('Invalid IP address format')
        return v

class DeviceResponse(DeviceBase):
    id: int
    is_reachable: bool
    last_ping_time: Optional[datetime]
    ping_response_time: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class DeviceSearch(BaseModel):
    query: str = Field(..., min_length=1, description="Search query (hostname or IP address)")

class DevicePingResult(BaseModel):
    device_id: int
    hostname: str
    ip_address: str
    is_reachable: bool
    response_time: Optional[str]
    timestamp: datetime