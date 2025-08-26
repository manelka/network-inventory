from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from app.crud.audit_log import audit_log_crud
from app.models.user import User
from app.models.device import Device
import json

class AuditService:
    """Centralized audit logging service"""
    
    def log_device_created(self, db: Session, device: Device, user: Optional[User] = None, 
                          user_ip: Optional[str] = None):
        """Log device creation"""
        username = user.username if user else "system"
        user_id = user.id if user else None
        
        new_values = {
            "hostname": device.hostname,
            "ip_address": device.ip_address,
            "device_type": device.device_type,
            "vendor": device.vendor,
            "model": device.model,
            "location": device.location
        }
        
        audit_log_crud.log_action(
            db=db,
            action="CREATE",
            resource_type="device",
            resource_id=device.id,
            resource_name=device.hostname,
            user_id=user_id,
            username=username,
            user_ip=user_ip,
            new_values=new_values,
            description=f"Device '{device.hostname}' ({device.ip_address}) created"
        )
    
    def log_device_updated(self, db: Session, device: Device, old_values: Dict[str, Any], 
                          new_values: Dict[str, Any], user: Optional[User] = None, 
                          user_ip: Optional[str] = None):
        """Log device update"""
        username = user.username if user else "system"
        user_id = user.id if user else None
        
        # Filter out unchanged values
        changed_fields = []
        for key, new_value in new_values.items():
            if key in old_values and old_values[key] != new_value:
                changed_fields.append(key)
        
        if changed_fields:
            audit_log_crud.log_action(
                db=db,
                action="UPDATE",
                resource_type="device",
                resource_id=device.id,
                resource_name=device.hostname,
                user_id=user_id,
                username=username,
                user_ip=user_ip,
                old_values={k: old_values.get(k) for k in changed_fields},
                new_values={k: new_values.get(k) for k in changed_fields},
                description=f"Device '{device.hostname}' updated - fields: {', '.join(changed_fields)}"
            )
    
    def log_device_deleted(self, db: Session, device: Device, user: Optional[User] = None, 
                          user_ip: Optional[str] = None):
        """Log device deletion"""
        username = user.username if user else "system"
        user_id = user.id if user else None
        
        old_values = {
            "hostname": device.hostname,
            "ip_address": device.ip_address,
            "device_type": device.device_type,
            "vendor": device.vendor,
            "model": device.model,
            "location": device.location
        }
        
        audit_log_crud.log_action(
            db=db,
            action="DELETE",
            resource_type="device",
            resource_id=device.id,
            resource_name=device.hostname,
            user_id=user_id,
            username=username,
            user_ip=user_ip,
            old_values=old_values,
            description=f"Device '{device.hostname}' ({device.ip_address}) deleted"
        )
    
    def log_device_search(self, db: Session, search_query: str, results_count: int, 
                         user: Optional[User] = None, user_ip: Optional[str] = None):
        """Log device search"""
        username = user.username if user else "anonymous"
        user_id = user.id if user else None
        
        audit_log_crud.log_action(
            db=db,
            action="SEARCH",
            resource_type="device",
            user_id=user_id,
            username=username,
            user_ip=user_ip,
            description=f"Device search: '{search_query}' - {results_count} results found"
        )
    
    def log_user_login(self, db: Session, user: User, user_ip: Optional[str] = None, 
                      success: bool = True):
        """Log user login attempt"""
        action = "LOGIN_SUCCESS" if success else "LOGIN_FAILED"
        description = f"User login {'successful' if success else 'failed'}"
        
        audit_log_crud.log_action(
            db=db,
            action=action,
            resource_type="user",
            resource_id=user.id,
            resource_name=user.username,
            user_id=user.id,
            username=user.username,
            user_ip=user_ip,
            description=description
        )
    
    def log_user_logout(self, db: Session, user: User, user_ip: Optional[str] = None):
        """Log user logout"""
        audit_log_crud.log_action(
            db=db,
            action="LOGOUT",
            resource_type="user",
            resource_id=user.id,
            resource_name=user.username,
            user_id=user.id,
            username=user.username,
            user_ip=user_ip,
            description="User logged out"
        )
    
    def log_ping_check(self, db: Session, device: Device, is_reachable: bool, 
                      response_time: Optional[str] = None, user: Optional[User] = None, 
                      user_ip: Optional[str] = None):
        """Log ping check"""
        username = user.username if user else "system"
        user_id = user.id if user else None
        
        status = "reachable" if is_reachable else "unreachable"
        description = f"Ping check: {device.hostname} ({device.ip_address}) is {status}"
        if response_time:
            description += f" - response time: {response_time}"
        
        audit_log_crud.log_action(
            db=db,
            action="PING_CHECK",
            resource_type="device",
            resource_id=device.id,
            resource_name=device.hostname,
            user_id=user_id,
            username=username,
            user_ip=user_ip,
            description=description
        )
    
    def log_system_action(self, db: Session, action: str, description: str, 
                         user: Optional[User] = None, user_ip: Optional[str] = None):
        """Log generic system action"""
        username = user.username if user else "system"
        user_id = user.id if user else None
        
        audit_log_crud.log_action(
            db=db,
            action=action,
            resource_type="system",
            user_id=user_id,
            username=username,
            user_ip=user_ip,
            description=description
        )

# Create instance
audit_service = AuditService()