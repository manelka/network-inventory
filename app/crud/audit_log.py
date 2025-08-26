from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.audit_log import AuditLog
from app.schemas.audit_log import AuditLogCreate
from datetime import datetime, timedelta
import json

class AuditLogCRUD:
    def create(self, db: Session, audit_data: AuditLogCreate, user_id: Optional[int], username: str) -> AuditLog:
        """Create a new audit log entry"""
        db_audit = AuditLog(
            action=audit_data.action,
            resource_type=audit_data.resource_type,
            resource_id=audit_data.resource_id,
            resource_name=audit_data.resource_name,
            user_id=user_id,
            username=username,
            user_ip=audit_data.user_ip,
            old_values=audit_data.old_values,
            new_values=audit_data.new_values,
            description=audit_data.description
        )
        db.add(db_audit)
        db.commit()
        db.refresh(db_audit)
        return db_audit

    def log_action(self, db: Session, action: str, resource_type: str, 
                   resource_id: Optional[int] = None, resource_name: Optional[str] = None,
                   user_id: Optional[int] = None, username: str = "system",
                   user_ip: Optional[str] = None, old_values: dict = None, 
                   new_values: dict = None, description: Optional[str] = None) -> AuditLog:
        """Convenience method to log an action"""
        audit_data = AuditLogCreate(
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            resource_name=resource_name,
            user_ip=user_ip,
            old_values=json.dumps(old_values) if old_values else None,
            new_values=json.dumps(new_values) if new_values else None,
            description=description
        )
        return self.create(db, audit_data, user_id, username)

    def get_all(self, db: Session, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Get all audit logs with pagination"""
        return db.query(AuditLog).order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()

    def get_by_user(self, db: Session, username: str, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Get audit logs by username"""
        return db.query(AuditLog).filter(
            AuditLog.username == username
        ).order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()

    def get_by_resource(self, db: Session, resource_type: str, resource_id: int, 
                       skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Get audit logs for a specific resource"""
        return db.query(AuditLog).filter(
            AuditLog.resource_type == resource_type,
            AuditLog.resource_id == resource_id
        ).order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()

    def get_by_action(self, db: Session, action: str, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Get audit logs by action type"""
        return db.query(AuditLog).filter(
            AuditLog.action == action
        ).order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()

    def get_recent(self, db: Session, hours: int = 24, limit: int = 100) -> List[AuditLog]:
        """Get recent audit logs within specified hours"""
        since = datetime.utcnow() - timedelta(hours=hours)
        return db.query(AuditLog).filter(
            AuditLog.timestamp >= since
        ).order_by(AuditLog.timestamp.desc()).limit(limit).all()

    def search(self, db: Session, query: str, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Search audit logs by description, username, or resource name"""
        search_pattern = f"%{query}%"
        from sqlalchemy import or_
        return db.query(AuditLog).filter(
            or_(
                AuditLog.description.ilike(search_pattern),
                AuditLog.username.ilike(search_pattern),
                AuditLog.resource_name.ilike(search_pattern)
            )
        ).order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()

    def count_total(self, db: Session) -> int:
        """Get total audit log count"""
        return db.query(AuditLog).count()

    def count_by_action(self, db: Session, action: str) -> int:
        """Get count of audit logs by action"""
        return db.query(AuditLog).filter(AuditLog.action == action).count()

    def delete_old_logs(self, db: Session, days: int = 90) -> int:
        """Delete audit logs older than specified days"""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        count = db.query(AuditLog).filter(AuditLog.timestamp < cutoff_date).count()
        db.query(AuditLog).filter(AuditLog.timestamp < cutoff_date).delete()
        db.commit()
        return count

# Create instance
audit_log_crud = AuditLogCRUD()