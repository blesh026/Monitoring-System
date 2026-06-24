from fastapi import FastAPI, Response , status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
from .. import model, schemma, utills
from ..database import engine, get_db


router = APIRouter(
    prefix="/users", # Prefix for all routes in this router
    tags=["Users"] # Tag for grouping routes in the documentation
)


@router.post("/register", status_code= status.HTTP_201_CREATED,response_model=schemma.userresponse) # for creating a new user and return the created user as response
def create_user(user: schemma.Usercreate, db: Session = Depends(get_db)):

    hashed_password = utills.hash_password(user.password)    # Hash the user's password before storing it
    user.password = hashed_password # Update the user object with the hashed password
    model_user=model.User(**user.dict()) # Unpack the Pydantic model's dictionary representation to create an instance of the SQLAlchemy model
    db.add(model_user)
    db.commit()
    db.refresh(model_user) # Refresh the instance to get the generated ID and other default
    return model_user


@router.get("/{id}",response_model=schemma.userresponse) # for getting any perticular user by id
def get_user(id:int, db: Session = Depends(get_db)):
    user = db.query(model.User).filter(model.User.id==id).first() # Query the database for the user with the specified ID and return the first result
    if user == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=F"User with id: {id} was not found")
    
    return user