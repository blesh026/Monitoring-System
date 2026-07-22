from pydantic import BaseModel,EmailStr,HttpUrl
from typing import List,Optional
from datetime import datetime

class ServiceCreate(BaseModel):
     name:str
     description:str
     Url:HttpUrl

class ServiceResponse(BaseModel):
    id:int
    name:str
    description:str|None
    Url:str
    owner_id: int
    
    class Config:
        orm_mode = True


class Usercreate(BaseModel):
    email:EmailStr
    password:str


class userresponse(BaseModel):
    id:int
    email:EmailStr
    creat_time: datetime
    services: List[ServiceResponse] = []

    class Config:
        orm_mode = True


class UserLogin(BaseModel):
    email:EmailStr
    password:str

class Token(BaseModel):
    access_token:str
    token_type:str

class TokenData(BaseModel):
    id: Optional[int] = None


# --- ALERT RULE SCHEMAS ---
class AlertRuleBase(BaseModel):
    max_latency: Optional[float] = 1000.0  # Allowed latency in milliseconds
    max_failure: int = 3                  # Consecutive failures allowed before alert
    enabled: bool = True

class AlertRuleCreate(AlertRuleBase):
    pass

class AlertRuleResponse(AlertRuleBase):
    id: int
    service_id: int

    class Config:
        from_attributes = True


# --- TRIGGERED ALERT SCHEMAS ---
class AlertResponse(BaseModel):
    id: int
    service_id: int
    alert_type: str    # "down", "slow", or "resolved"
    message: str
    severity: str      # "CRITICAL", "WARNING", or "INFO"
    created_at: datetime

    class Config:
        from_attributes = True
