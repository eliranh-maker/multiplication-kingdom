import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api import auth, webhook, conversations, tasks, clients, analytics, websocket

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

app = FastAPI(
    title="AAI - Accountant-AI Insights",
    description="AI-powered WhatsApp management dashboard for accounting firms",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(auth.router)
app.include_router(webhook.router)
app.include_router(conversations.router)
app.include_router(tasks.router)
app.include_router(clients.router)
app.include_router(analytics.router)
app.include_router(websocket.router)


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "aai-backend"}
