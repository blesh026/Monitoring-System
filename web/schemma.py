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
