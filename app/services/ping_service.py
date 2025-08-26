import asyncio
import time
from typing import List, Tuple, Optional
from icmplib import ping, NameLookupError, ICMPLibError
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.crud.device import device_crud
from app.crud.audit_log import audit_log_crud
from app.models.device import Device
import logging

logger = logging.getLogger(__name__)

class PingService:
    def __init__(self):
        self.ping_timeout = 3  # seconds
        self.ping_count = 3
    
    async def ping_device(self, ip_address: str) -> Tuple[bool, Optional[str]]:
        """
        Ping a single device and return reachability status and response time
        Returns: (is_reachable, response_time_ms)
        """
        try:
            # Use synchronous ping in async context
            host = ping(ip_address, count=self.ping_count, timeout=self.ping_timeout)
            
            if host.is_alive:
                response_time = f"{host.avg_rtt:.2f}ms"
                return True, response_time
            else:
                return False, None
                
        except NameLookupError:
            logger.warning(f"Name lookup failed for {ip_address}")
            return False, None
        except ICMPLibError as e:
            logger.error(f"ICMP error for {ip_address}: {e}")
            return False, None
        except Exception as e:
            logger.error(f"Unexpected error pinging {ip_address}: {e}")
            return False, None
    
    async def ping_multiple_devices(self, devices: List[Device]) -> List[Tuple[Device, bool, Optional[str]]]:
        """
        Ping multiple devices concurrently
        Returns: List of (device, is_reachable, response_time)
        """
        tasks = []
        for device in devices:
            task = asyncio.create_task(self._ping_device_with_info(device))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and return valid results
        valid_results = []
        for result in results:
            if not isinstance(result, Exception):
                valid_results.append(result)
            else:
                logger.error(f"Error in ping task: {result}")
        
        return valid_results
    
    async def _ping_device_with_info(self, device: Device) -> Tuple[Device, bool, Optional[str]]:
        """Helper method to ping a device and return device info with result"""
        is_reachable, response_time = await self.ping_device(device.ip_address)
        return device, is_reachable, response_time
    
    def update_device_status(self, db: Session, device_id: int, is_reachable: bool, 
                           response_time: Optional[str] = None, log_audit: bool = True) -> Optional[Device]:
        """Update device reachability status in database"""
        try:
            device = device_crud.update_reachability(db, device_id, is_reachable, response_time)
            
            if device and log_audit:
                # Log the ping result
                status = "reachable" if is_reachable else "unreachable"
                description = f"Device ping check: {status}"
                if response_time:
                    description += f" (response time: {response_time})"
                
                audit_log_crud.log_action(
                    db=db,
                    action="PING_CHECK",
                    resource_type="device",
                    resource_id=device.id,
                    resource_name=device.hostname,
                    username="system",
                    description=description
                )
            
            return device
        except Exception as e:
            logger.error(f"Error updating device status for device {device_id}: {e}")
            return None
    
    async def ping_all_devices(self, batch_size: int = 10) -> dict:
        """
        Ping all devices in the database and update their status
        Returns summary statistics
        """
        db = SessionLocal()
        try:
            # Get all devices
            devices = device_crud.get_all(db, limit=1000)  # Adjust limit as needed
            
            if not devices:
                return {"total": 0, "reachable": 0, "unreachable": 0, "errors": 0}
            
            logger.info(f"Starting ping check for {len(devices)} devices")
            
            # Process devices in batches to avoid overwhelming the network
            results = {"total": len(devices), "reachable": 0, "unreachable": 0, "errors": 0}
            
            for i in range(0, len(devices), batch_size):
                batch = devices[i:i + batch_size]
                batch_results = await self.ping_multiple_devices(batch)
                
                # Update database with results
                for device, is_reachable, response_time in batch_results:
                    try:
                        self.update_device_status(db, device.id, is_reachable, response_time, log_audit=False)
                        if is_reachable:
                            results["reachable"] += 1
                        else:
                            results["unreachable"] += 1
                    except Exception as e:
                        logger.error(f"Error updating device {device.id}: {e}")
                        results["errors"] += 1
                
                # Small delay between batches
                if i + batch_size < len(devices):
                    await asyncio.sleep(0.5)
            
            # Log summary audit entry
            audit_log_crud.log_action(
                db=db,
                action="BULK_PING_CHECK",
                resource_type="system",
                username="system",
                description=f"Bulk ping check completed: {results['reachable']} reachable, {results['unreachable']} unreachable, {results['errors']} errors"
            )
            
            logger.info(f"Ping check completed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Error in ping_all_devices: {e}")
            return {"total": 0, "reachable": 0, "unreachable": 0, "errors": 1}
        finally:
            db.close()
    
    async def ping_single_device_by_id(self, device_id: int) -> dict:
        """
        Ping a single device by ID and update its status
        Returns the ping result
        """
        db = SessionLocal()
        try:
            device = device_crud.get(db, device_id)
            if not device:
                return {"error": "Device not found"}
            
            is_reachable, response_time = await self.ping_device(device.ip_address)
            
            # Update device status
            updated_device = self.update_device_status(db, device_id, is_reachable, response_time)
            
            return {
                "device_id": device_id,
                "hostname": device.hostname,
                "ip_address": device.ip_address,
                "is_reachable": is_reachable,
                "response_time": response_time,
                "timestamp": updated_device.last_ping_time.isoformat() if updated_device else None
            }
            
        except Exception as e:
            logger.error(f"Error pinging device {device_id}: {e}")
            return {"error": str(e)}
        finally:
            db.close()

# Create instance
ping_service = PingService()