from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app import Config

# easy references
COLLECTIONS = {
    'tenants': 'tenants',
    'admins': 'admins',
    'rooms': 'rooms',
    'complaints': 'complaints'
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
        await self.db[COLLECTIONS['tenants']].create_index([("tenant_id", 1)])


mongo = Database()