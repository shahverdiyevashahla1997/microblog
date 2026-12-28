import os

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import root_router, router

app = FastAPI(
    title="Microblog API",
    description="РљРѕСЂРїРѕСЂР°С‚РёРІРЅС‹Р№ СЃРµСЂРІРёСЃ РјРёРєСЂРѕР±Р»РѕРіРѕРІ",
    version="1.0.0",
)

app.include_router(root_router)
app.include_router(router, prefix="/api")

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

FRONTEND_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "frontend", "dist"
)

if os.path.isdir(FRONTEND_DIR):
    for sub in ("css", "js", "img", "fonts"):
        sub_path = os.path.join(FRONTEND_DIR, sub)
        if os.path.isdir(sub_path):
            app.mount(
                f"/{sub}", StaticFiles(directory=sub_path), name=f"frontend_{sub}"
            )

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = os.path.join(FRONTEND_DIR, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        index_path = os.path.join(FRONTEND_DIR, "index.html")
        if os.path.isfile(index_path):
            return FileResponse(index_path)
        return {"message": "Frontend not found. Place built files in frontend/dist/"}
else:

    @app.get("/")
    def root():
        return {"message": "Microblog API is running. Docs at /docs"}
