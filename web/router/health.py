# web/router/health.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

# Relative imports to look up one directory to web/
from ..database import get_db
from .. import model, oauth, schemma

router = APIRouter(
    prefix="/health",
    tags=["Health & Analytics"]
)

# Endpoint to get historical checks for a service
# web/router/health.py
@router.get("/{service_id}")
def get_service_history(
    service_id: int, 
    db: Session = Depends(get_db), 
    current_user: model.User = Depends(oauth.get_current_user)
):
    service = db.query(model.Services).filter(
        model.Services.id == service_id, 
        model.Services.owner_id == current_user.id
    ).first()
    
    if not service:
        raise HTTPException(status_code=404, detail="Service not found or unauthorized")
        
    logs = db.query(model.ServiceHistory)\
             .filter(model.ServiceHistory.service_id == service_id)\
             .order_by(model.ServiceHistory.checked_at.desc())\
             .limit(50)\
             .all()
             
    return {
        "service_name": service.name,
        "url": service.Url,
        "current_status": service.status,
        "last_checked": service.last_checked,
        "last_response_time_ms": service.last_response_time, # 👈 Added
        "history_logs": [
            {
                "id": log.id,
                "status_code": log.status_code,
                "is_online": log.is_online,
                "checked_at": log.checked_at,
                "response_time_ms": log.response_time, # 👈 Added
                "error_message": log.error_message
            } for log in logs
        ]
    }