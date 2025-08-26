from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.crud.device import device_crud
from app.services.audit_service import audit_service
from app.services.ping_service import ping_service
from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceResponse, DeviceSearch
from app.models.device import Device
import asyncio

router = APIRouter(prefix="/devices", tags=["devices"])

def get_client_ip(request: Request) -> str:
    """Extract client IP address from request"""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host

@router.post("/", response_model=DeviceResponse)
async def create_device(device_data: DeviceCreate, request: Request, db: Session = Depends(get_db)):
    """Create a new network device"""
    
    # Check if hostname already exists
    existing_hostname = device_crud.get_by_hostname(db, device_data.hostname)
    if existing_hostname:
        raise HTTPException(status_code=400, detail="Hostname already exists")
    
    # Check if IP address already exists
    existing_ip = device_crud.get_by_ip(db, device_data.ip_address)
    if existing_ip:
        raise HTTPException(status_code=400, detail="IP address already exists")
    
    # Create the device
    device = device_crud.create(db, device_data)
    
    # Log the creation
    client_ip = get_client_ip(request)
    audit_service.log_device_created(db, device, user_ip=client_ip)
    
    # Perform initial ping test
    asyncio.create_task(ping_service.ping_single_device_by_id(device.id))
    
    return device

@router.get("/", response_model=List[DeviceResponse])
def get_devices(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get all devices with pagination"""
    devices = device_crud.get_all(db, skip=skip, limit=limit)
    return devices

@router.get("/search", response_model=List[DeviceResponse])
def search_devices(
    q: str = Query(..., min_length=1, description="Search query (hostname, IP, location, or description)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    request: Request = None,
    db: Session = Depends(get_db)
):
    """Search devices by hostname, IP address, location, or description"""
    devices = device_crud.search(db, q, skip=skip, limit=limit)
    
    # Log the search
    client_ip = get_client_ip(request) if request else None
    audit_service.log_device_search(db, q, len(devices), user_ip=client_ip)
    
    return devices

@router.get("/stats")
def get_device_stats(db: Session = Depends(get_db)):
    """Get device statistics"""
    total_devices = device_crud.count_total(db)
    reachable_devices = device_crud.count_reachable(db)
    unreachable_devices = total_devices - reachable_devices
    
    return {
        "total_devices": total_devices,
        "reachable_devices": reachable_devices,
        "unreachable_devices": unreachable_devices,
        "reachability_percentage": round((reachable_devices / total_devices * 100) if total_devices > 0 else 0, 2)
    }

@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(device_id: int, db: Session = Depends(get_db)):
    """Get a specific device by ID"""
    device = device_crud.get(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device

@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: int, 
    device_data: DeviceUpdate, 
    request: Request,
    db: Session = Depends(get_db)
):
    """Update device information"""
    
    # Get existing device
    existing_device = device_crud.get(db, device_id)
    if not existing_device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Store old values for audit
    old_values = {
        "hostname": existing_device.hostname,
        "ip_address": existing_device.ip_address,
        "device_type": existing_device.device_type,
        "vendor": existing_device.vendor,
        "model": existing_device.model,
        "os_version": existing_device.os_version,
        "location": existing_device.location,
        "description": existing_device.description,
        "management_port": existing_device.management_port,
        "snmp_community": existing_device.snmp_community
    }
    
    # Check for conflicts if hostname or IP is being changed
    update_data = device_data.dict(exclude_unset=True)
    
    if "hostname" in update_data and update_data["hostname"] != existing_device.hostname:
        conflict = device_crud.get_by_hostname(db, update_data["hostname"])
        if conflict and conflict.id != device_id:
            raise HTTPException(status_code=400, detail="Hostname already exists")
    
    if "ip_address" in update_data and update_data["ip_address"] != existing_device.ip_address:
        conflict = device_crud.get_by_ip(db, update_data["ip_address"])
        if conflict and conflict.id != device_id:
            raise HTTPException(status_code=400, detail="IP address already exists")
    
    # Update the device
    updated_device = device_crud.update(db, device_id, device_data)
    
    # Log the update
    client_ip = get_client_ip(request)
    audit_service.log_device_updated(db, updated_device, old_values, update_data, user_ip=client_ip)
    
    # If IP address changed, perform new ping test
    if "ip_address" in update_data:
        asyncio.create_task(ping_service.ping_single_device_by_id(device_id))
    
    return updated_device

@router.delete("/{device_id}")
def delete_device(device_id: int, request: Request, db: Session = Depends(get_db)):
    """Delete a device"""
    
    # Get device for audit logging
    device = device_crud.get(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Log the deletion before actually deleting
    client_ip = get_client_ip(request)
    audit_service.log_device_deleted(db, device, user_ip=client_ip)
    
    # Delete the device
    success = device_crud.delete(db, device_id)
    if not success:
        raise HTTPException(status_code=404, detail="Device not found")
    
    return {"message": "Device deleted successfully"}

@router.post("/{device_id}/ping")
async def ping_device(device_id: int, request: Request, db: Session = Depends(get_db)):
    """Ping a specific device to check reachability"""
    
    device = device_crud.get(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Perform ping
    result = await ping_service.ping_single_device_by_id(device_id)
    
    # Log the ping check
    client_ip = get_client_ip(request)
    audit_service.log_ping_check(
        db, device, result.get("is_reachable", False), 
        result.get("response_time"), user_ip=client_ip
    )
    
    return result

@router.post("/ping-all")
async def ping_all_devices(request: Request, db: Session = Depends(get_db)):
    """Ping all devices to check reachability"""
    
    # Log the bulk ping operation
    client_ip = get_client_ip(request)
    audit_service.log_system_action(
        db, "BULK_PING_INITIATED", "Bulk ping operation initiated", user_ip=client_ip
    )
    
    # Perform bulk ping
    result = await ping_service.ping_all_devices()
    
    return result

@router.get("/unreachable/list", response_model=List[DeviceResponse])
def get_unreachable_devices(db: Session = Depends(get_db)):
    """Get all unreachable devices"""
    devices = device_crud.get_unreachable_devices(db)
    return devices

@router.get("/reachable/list", response_model=List[DeviceResponse])
def get_reachable_devices(db: Session = Depends(get_db)):
    """Get all reachable devices"""
    devices = device_crud.get_reachable_devices(db)
    return devices