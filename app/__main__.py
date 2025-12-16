import uvicorn

from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from .routes.login import router
from .database.connections import mongo

from app import LOGGER


@asynccontextmanager
async def lifespan(app: FastAPI):
    await mongo.connect()
    LOGGER.info("Database Initialised")
    
    yield
        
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
api_server.include_router(router)


if __name__ == '__main__':
    uvicorn.run(api_server, host="0.0.0.0", port=8501, log_level="info")