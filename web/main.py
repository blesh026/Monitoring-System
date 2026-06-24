from fastapi import FastAPI

from . import model,schemma
from .database import engine, get_db
from .router import user,authentication,services,health,metrics
from web.monitor import start_monitoring_clock, scheduler
from contextlib import asynccontextmanager


model.Base.metadata.create_all(bind=engine)



@asynccontextmanager
async def lifespan(web: FastAPI):
    # ---- STARTUP ----
    start_monitoring_clock()
    
    yield  # Your app handles traffic here...
    
    # ---- SHUTDOWN ----
    scheduler.shutdown()
    print(" Background Monitor turned off cleanly.")

web = FastAPI(lifespan=lifespan)

# Your include_routers go below here...

web.include_router(user.router) # Include the user router in the main application
web.include_router(authentication.router)
web.include_router(services.router)
web.include_router(health.router)
web.include_router(metrics.router)
 # Include the authentication router in the main application

    


 

    