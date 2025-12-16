from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING

from app import Config, LOGGER

# easy references
COLLECTIONS = {
    'tenants': 'tenants',
    'admins': 'admins',
    'rooms': 'rooms',
    'complaints': 'complaints',
    'rents': 'rents'
}

class Database:
    client: AsyncIOMotorClient
    db: AsyncIOMotorDatabase

    def __init__(self):
        self.mongodb_url = Config.DATABASE_URL
        self.database_name = Config.DATABASE_NAME
        
    async def connect(self):
        self.client = AsyncIOMotorClient(self.mongodb_url)
        self.db = self.client[self.database_name]
        await self._create_indexes()
        
    async def disconnect(self):
        if self.client:
            self.client.close()

    async def _create_indexes(self):
        LOGGER.debug("Creating indexes...")

        await self.db[COLLECTIONS['admins']].create_index(
            [("email", ASCENDING)], unique=True
        )
        await self.db[COLLECTIONS['admins']].create_index(
            [("username", ASCENDING)], unique=True
        )

        await self.db[COLLECTIONS['tenants']].create_index(
            [("email", ASCENDING)], unique=True
        )
        await self.db[COLLECTIONS['tenants']].create_index(
            [("phone", ASCENDING)], unique=True
        )

        await self.db[COLLECTIONS['tenants']].create_index(
            [("room_id", ASCENDING)]
        )

        await self.db[COLLECTIONS['tenants']].create_index(
            [("tenant_id", ASCENDING)]
        )

        await self.db[COLLECTIONS['rooms']].create_index(
            [("room_number", ASCENDING)], unique=True
        )

        await self.db[COLLECTIONS['rooms']].create_index(
            [("floor", ASCENDING), ("is_occupied", ASCENDING)]
        )

        await self.db[COLLECTIONS['complaints']].create_index(
            [("status", ASCENDING)]
        )

        await self.db[COLLECTIONS['complaints']].create_index(
            [("tenant_id", ASCENDING)]
        )

        await self.db[COLLECTIONS['complaints']].create_index(
            [("created_at", DESCENDING)]
        )

        LOGGER.debug("Indexes created successfully.")


mongo = Database()