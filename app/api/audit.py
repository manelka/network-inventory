from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.crud.audit_log import audit_log_crud
from app.schemas.audit_log import AuditLogResponse
from datetime import datetime

router = APIRouter(prefix="/audit", tags=["audit"])

@router.get("/logs", response_model=List[AuditLogResponse])
def get_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    action: Optional[str] = Query(None, description="Filter by action type"),
    username: Optional[str] = Query(None, description="Filter by username"),
    resource_type: Optional[str] = Query(None, description="Filter by resource type"),
    hours: Optional[int] = Query(None, ge=1, le=168, description="Get logs from last N hours"),
    search: Optional[str] = Query(None, description="Search logs"),
    db: Session = Depends(get_db)
):
    """Get audit logs with various filters"""
    
    if hours:
        # Get recent logs
        logs = audit_log_crud.get_recent(db, hours=hours, limit=limit)
    elif action:
        # Filter by action
        logs = audit_log_crud.get_by_action(db, action, skip=skip, limit=limit)
    elif username:
        # Filter by username
        logs = audit_log_crud.get_by_user(db, username, skip=skip, limit=limit)
    elif search:
        # Search logs
        logs = audit_log_crud.search(db, search, skip=skip, limit=limit)
    else:
        # Get all logs
        logs = audit_log_crud.get_all(db, skip=skip, limit=limit)
    
    return logs

@router.get("/logs/device/{device_id}", response_model=List[AuditLogResponse])
def get_device_audit_logs(
    device_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get audit logs for a specific device"""
    logs = audit_log_crud.get_by_resource(db, "device", device_id, skip=skip, limit=limit)
    return logs

@router.get("/logs/user/{username}", response_model=List[AuditLogResponse])
def get_user_audit_logs(
    username: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get audit logs for a specific user"""
    logs = audit_log_crud.get_by_user(db, username, skip=skip, limit=limit)
    return logs

@router.get("/stats")
def get_audit_stats(
    hours: int = Query(24, ge=1, le=168, description="Get stats from last N hours"),
    db: Session = Depends(get_db)
):
    """Get audit statistics"""
    
    # Get recent logs for analysis
    recent_logs = audit_log_crud.get_recent(db, hours=hours, limit=10000)
    
    # Count by action types
    action_counts = {}
    user_counts = {}
    resource_counts = {}
    
    for log in recent_logs:
        # Count actions
        action_counts[log.action] = action_counts.get(log.action, 0) + 1
        
        # Count users
        user_counts[log.username] = user_counts.get(log.username, 0) + 1
        
        # Count resource types
        resource_counts[log.resource_type] = resource_counts.get(log.resource_type, 0) + 1
    
    return {
        "total_logs": len(recent_logs),
        "hours_analyzed": hours,
        "most_active_users": sorted(user_counts.items(), key=lambda x: x[1], reverse=True)[:10],
        "most_common_actions": sorted(action_counts.items(), key=lambda x: x[1], reverse=True)[:10],
        "resource_activity": sorted(resource_counts.items(), key=lambda x: x[1], reverse=True)
    }

@router.get("/actions")
def get_available_actions(db: Session = Depends(get_db)):
    """Get list of all action types in the audit logs"""
    # This would typically be a more efficient query, but for simplicity:
    logs = audit_log_crud.get_all(db, limit=10000)
    actions = list(set(log.action for log in logs))
    return {"actions": sorted(actions)}

@router.get("/users")
def get_audit_users(db: Session = Depends(get_db)):
    """Get list of all users who have audit entries"""
    logs = audit_log_crud.get_all(db, limit=10000)
    users = list(set(log.username for log in logs))
    return {"users": sorted(users)}

@router.delete("/logs/cleanup")
def cleanup_old_logs(
    days: int = Query(90, ge=1, le=365, description="Delete logs older than N days"),
    db: Session = Depends(get_db)
):
    """Delete old audit logs (admin only)"""
    deleted_count = audit_log_crud.delete_old_logs(db, days=days)
    
    # Log this cleanup action
    audit_log_crud.log_action(
        db=db,
        action="AUDIT_CLEANUP",
        resource_type="system",
        username="admin",
        description=f"Deleted {deleted_count} audit logs older than {days} days"
    )
    
    return {
        "message": f"Successfully deleted {deleted_count} audit logs older than {days} days",
        "deleted_count": deleted_count
    }