from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .. import model,schemma, database, utills,oauth

router = APIRouter(
    tags=["AUTHENTICATION"] # Tag for grouping routes in the documentation
)
@router.post("/userlogin",response_model=schemma.Token)
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):

    user=db.query(model.User).filter(model.User.email == user_credentials.username).first() # Query the database for the user with the specified email and return the first result
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"invalid credentials")

    if not utills.verify_password(user_credentials.password, user.password): # Verify the provided password against the stored hashed password
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"invalid credentials")
    
    access_token = oauth.create_access_token(data={"user_id":user.id})

    return{"access_token":access_token,"token_type":"bearer"}