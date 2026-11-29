from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.v1.devices import router as devices_router
from backend.app.api.v1.products import router as products_router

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
    return {
        "message": "Welcome to Sensi Store API",
        "docs_url": "/docs",
        "health": "/healthz"
    }
