import asyncio
from app.database import engine  # your database.py
from app.models.base import Base

# ===================================

from app.models.users import User
from app.models.song import Song
from app.models.favorite import Favorite



# ===================================


async def init_db():
    async with engine.begin() as conn:
        # Create all tables defined in Base.metadata
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Tables created in Neon!")

# Run the async function
asyncio.run(init_db())
