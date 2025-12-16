import uvicorn

from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from .routes.login import login_router
from .routes.admin import admin_router
from .routes.user import user_router
from .database.connections import mongo

from app.core.scheduler import generate_monthly_rents

from app import LOGGER

scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup Logic ---
    await mongo.connect()
    LOGGER.info("Database Initialised")

    scheduler.add_job(
        generate_monthly_rents, 
        trigger=CronTrigger(day=1, hour=0, minute=0)
    )
    scheduler.start()
    LOGGER.info("Scheduler Started: Rent generation automated for 1st of the month")
    
    yield
        
    scheduler.shutdown()
    LOGGER.info("Scheduler Shut Down")

    await mongo.disconnect()
    LOGGER.info("Database Disconnected")


api_server = FastAPI(title="API", lifespan=lifespan)

api_server.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
api_server.include_router(login_router)
api_server.include_router(admin_router)
api_server.include_router(user_router)


if __name__ == '__main__':
    uvicorn.run(api_server, host="0.0.0.0", port=8501, log_level="info")