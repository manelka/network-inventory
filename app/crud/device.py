from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional
from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceUpdate
from datetime import datetime

class DeviceCRUD:
    def create(self, db: Session, device_data: DeviceCreate) -> Device:
        """Create a new device"""
        db_device = Device(**device_data.dict())
        db.add(db_device)
        db.commit()
        db.refresh(db_device)
        return db_device

    def get(self, db: Session, device_id: int) -> Optional[Device]:
        """Get device by ID"""
        return db.query(Device).filter(Device.id == device_id).first()

    def get_by_hostname(self, db: Session, hostname: str) -> Optional[Device]:
        """Get device by hostname"""
        return db.query(Device).filter(Device.hostname == hostname).first()

    def get_by_ip(self, db: Session, ip_address: str) -> Optional[Device]:
        """Get device by IP address"""
        return db.query(Device).filter(Device.ip_address == ip_address).first()

    def get_all(self, db: Session, skip: int = 0, limit: int = 100) -> List[Device]:
        """Get all devices with pagination"""
        return db.query(Device).offset(skip).limit(limit).all()

    def search(self, db: Session, query: str, skip: int = 0, limit: int = 100) -> List[Device]:
        """Search devices by hostname or IP address"""
        search_pattern = f"%{query}%"
        return db.query(Device).filter(
            or_(
                Device.hostname.ilike(search_pattern),
                Device.ip_address.ilike(search_pattern),
                Device.description.ilike(search_pattern),
                Device.location.ilike(search_pattern)
            )
        ).offset(skip).limit(limit).all()

    def update(self, db: Session, device_id: int, device_data: DeviceUpdate) -> Optional[Device]:
        """Update device information"""
        db_device = self.get(db, device_id)
        if not db_device:
            return None
        
        update_data = device_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_device, field, value)
        
        db.commit()
        db.refresh(db_device)
        return db_device

    def update_reachability(self, db: Session, device_id: int, is_reachable: bool, 
                          response_time: Optional[str] = None) -> Optional[Device]:
        """Update device reachability status"""
        db_device = self.get(db, device_id)
        if not db_device:
            return None
        
        db_device.is_reachable = is_reachable
        db_device.last_ping_time = datetime.utcnow()
        db_device.ping_response_time = response_time
        
        db.commit()
        db.refresh(db_device)
        return db_device

    def delete(self, db: Session, device_id: int) -> bool:
        """Delete a device"""
        db_device = self.get(db, device_id)
        if not db_device:
            return False
        
        db.delete(db_device)
        db.commit()
        return True

    def get_unreachable_devices(self, db: Session) -> List[Device]:
        """Get all unreachable devices"""
        return db.query(Device).filter(Device.is_reachable == False).all()

    def get_reachable_devices(self, db: Session) -> List[Device]:
        """Get all reachable devices"""
        return db.query(Device).filter(Device.is_reachable == True).all()

    def count_total(self, db: Session) -> int:
        """Get total device count"""
        return db.query(Device).count()

    def count_reachable(self, db: Session) -> int:
        """Get reachable device count"""
        return db.query(Device).filter(Device.is_reachable == True).count()

# Create instance
device_crud = DeviceCRUD()