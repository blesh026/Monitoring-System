from fastapi import FastAPI, Response , status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
from typing import List
from .. import model, schemma, utills,oauth
from ..database import engine, get_db


# All endpoints in this file automatically start with /services
router = APIRouter(prefix="/services", tags=["Services"])


# --- 1. CREATE (POST) ---
# Removed {user_id} from the path. We get the ID safely from the token!
@router.post("/", response_model=schemma.ServiceResponse, status_code=status.HTTP_201_CREATED)
def create_service(service: schemma.ServiceCreate, db: Session = Depends(get_db), current_user: model.User = Depends(oauth.get_current_user)):
    service_data = service.model_dump()
    service_data["Url"] = str(service_data["Url"])  # Fixed capitalization
    
    # Force the owner_id to be the person who is currently logged in
    db_service = model.Services(**service_data, owner_id=current_user.id)
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service

# --- 2. READ ALL (GET) ---
@router.get("/get", response_model=List[schemma.ServiceResponse])
def read_all_services(db: Session = Depends(get_db), current_user: int = Depends(oauth.get_current_user)):
    # Note: If you only want users to see THEIR OWN services, change this to:
    # services = db.query(model.Services).filter(model.Services.owner_id == current_user).offset(skip).limit(limit).all()
    services = db.query(model.Services).filter(model.Services.owner_id==current_user.id).all()
    return services

# --- 3. READ SINGLE (GET) ---
@router.get("/{service_id}", response_model=schemma.ServiceResponse)
def read_single_service(service_id: int, db: Session = Depends(get_db), current_user: int = Depends(oauth.get_current_user)):
    db_service = db.query(model.Services).filter(model.Services.id == service_id).first()
    if not db_service:
        raise HTTPException(status_code=404, detail="Service not found")
    if db_service.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action")
    return db_service

# --- 4. UPDATE (PUT) ---
@router.put("/{service_id}", response_model=schemma.ServiceResponse)
def update_service(service_id: int, service_update: schemma.ServiceCreate, db: Session = Depends(get_db), current_user: int = Depends(oauth.get_current_user)):
    db_service = db.query(model.Services).filter(model.Services.id == service_id).first()
    
    if not db_service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")
    
    # SECURITY CHECK: Does this service belong to the person trying to update it?
    if db_service.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action")
    
    update_data = service_update.model_dump()
    update_data["Url"] = str(update_data["Url"]) 
    
    for key, value in update_data.items():
        setattr(db_service, key, value)
        
    db.commit()
    db.refresh(db_service)
    return db_service

# --- 5. DELETE (DELETE) ---
@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(service_id: int, db: Session = Depends(get_db), current_user: int = Depends(oauth.get_current_user)):
    db_service = db.query(model.Services).filter(model.Services.id == service_id).first()
    
    if not db_service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")
        
    # SECURITY CHECK: Does this service belong to the person trying to delete it?
    if db_service.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action")
        
    db.delete(db_service)
    db.commit()
    return None  # 204 NO CONTENT requires returning nothing
