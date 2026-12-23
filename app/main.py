from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import init_db
from app.routers import auth_router, users_router, tasks_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # При запуске приложения создаем таблицы в БД
    await init_db()
    yield
    # Здесь можно добавить логику при завершении работы приложения

app = FastAPI(
    title="Task Tracker API",
    description="REST API для управления личными задачами",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(tasks_router)

@app.get("/")
async def root():
    return {"message": "Task Tracker API is running. Visit /docs for Swagger UI."}
