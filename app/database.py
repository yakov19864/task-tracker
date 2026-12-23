from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)
Base = declarative_base()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

# Функция для создания таблиц (вызовем в main.py)
async def init_db():
    from app.models import User, Task  # Импортируем модели, чтобы они зарегистрировались
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
