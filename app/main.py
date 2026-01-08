from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from pathlib import Path
from fastapi.responses import FileResponse
from app.api.routes import tweets_router, users_router, media_router
from app.core.config import settings


os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="Twitter Corp API",
    description="Корпоративный сервис микроблогов",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.mount(
    "/media",
    StaticFiles(directory=settings.UPLOAD_DIR),
    name="media"
)

app.mount(
    '/static',
    StaticFiles(directory='app/static'),
    name='frontend_static'
)
# Подключаем роутеры
app.include_router(
    tweets_router,
    tags=["tweets"]
)

app.include_router(
    users_router,
    tags=["users"]
)

app.include_router(
    media_router,
    tags=["media"]
)


@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return FileResponse("app/static/index.html")


@app.get("/api/health")
async def health_check():
    """Проверка здоровья приложения"""
    return {"status": "healthy"}

@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    """
        SPA обработчик - отдаёт статические файлы или index.html
        Все пути кроме /api/* ведут на фронтенд
        """
    if full_path.startswith("api/"):
        return
    static_path = f"app/static/{full_path}"
    if os.path.exists(static_path) and os.path.isfile(static_path):
        return FileResponse(static_path)

    return FileResponse("app/static/index.html")