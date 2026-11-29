from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import sqlite3
from backend.app.api.v1.devices import router as devices_router
from backend.app.api.v1.products import router as products_router


def ensure_database_schema():
    from backend.app.database.connection import default_database

    if not default_database.is_file():
        return

    connection = sqlite3.connect(default_database)
    try:
        columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(product_devices)")
        }
        if "updated_at" not in columns:
            connection.execute(
                "ALTER TABLE product_devices "
                "ADD COLUMN updated_at TIMESTAMP"
            )
            connection.commit()
    finally:
        connection.close()


ensure_database_schema()

app = FastAPI(
    title="Sensi Store API",
    description="Backend API for Free Fire Sensitivity Digital Marketplace",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(devices_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")

@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "sensi-store-api", "version": "1.0.0"}

@app.get("/")
def root():
    index_file = Path(__file__).resolve().parents[2] / "frontend" / "dist" / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)
    return {
        "message": "Welcome to Sensi Store API",
        "docs_url": "/docs",
        "health": "/healthz",
    }

frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if (frontend_dist / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

@app.get("/{full_path:path}", include_in_schema=False)
def frontend_routes(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found")
    index_file = frontend_dist / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)
    return {"detail": "Frontend build not found"}
