# web/router/metrics.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from datetime import timezone, timedelta
from .. import model, oauth

router = APIRouter(
    prefix="/metrics",
    tags=["Metrics & Analytics"]
)

# 📊 ENDPOINT 1: Just the Top-Level KPI Numbers
@router.get("/{service_id}/summary")
def get_metrics_summary(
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
             .limit(100)\
             .all()
             
    total_checks = len(logs)
    failed_checks = 0
    total_response_time = 0
    valid_response_count = 0
    
    for log in logs:
        if not log.is_online:
            failed_checks += 1
        if log.response_time is not None:
            total_response_time += log.response_time
            valid_response_count += 1

    if total_checks > 0:
        failure_rate = round((failed_checks / total_checks) * 100, 2)
        uptime_percentage = round(100.0 - failure_rate, 2)
    else:
        failure_rate = 0.0
        uptime_percentage = 100.0
        
    if valid_response_count > 0:
        avg_response_time = round(total_response_time / valid_response_count, 2)
    else:
        avg_response_time = 0.0
             
    return {
        "uptime_percentage": uptime_percentage,
        "failure_rate": failure_rate,
        "avg_response_time": avg_response_time,
        "total_checks": total_checks
    }

# 📈 ENDPOINT 2: Just the Time-Series Chart Data
@router.get("/{service_id}/chart")
def get_metrics_chart(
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
             .limit(100)\
             .all()
    # Create an IST timezone object
    IST = timezone(timedelta(hours=5, minutes=30))         
    response_time_chart = []
    
    for log in logs:
        utc_time = log.checked_at.replace(tzinfo=timezone.utc)
        
        # 2. Convert to Indian Standard Time (IST)
        local_time = utc_time.astimezone(IST)
        
        # 3. 🎯 FORMAT AS "YYYY-MM-DDTHH:MM:SS"
        time_string = local_time.strftime("%Y-%m-%dT%H:%M:%S")
        response_time_chart.append({
            "time": time_string,
            "response_time": log.response_time or 0
        })

    response_time_chart.reverse()
             
    return response_time_chart