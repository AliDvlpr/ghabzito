from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
import os
from dotenv import load_dotenv

from bot import bot, set_webhook, remove_webhook, process_update
from auth import get_current_user, telegram_auth

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
WEBAPP_URL = os.getenv("WEBAPP_URL", "http://localhost:8000")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await set_webhook()
    yield
    await remove_webhook()


app = FastAPI(lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)

templates = Jinja2Templates(directory="templates")

if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request, user=Depends(get_current_user)):
    return templates.TemplateResponse("index.html", {"request": request, "user": user})


@app.get("/login")
async def login(request: Request):
    return templates.TemplateResponse("login.html", {
        "request": request,
        "bot_username": os.getenv("BOT_USERNAME"),
        "webapp_url": WEBAPP_URL
    })


@app.get("/auth/telegram")
async def telegram_login(request: Request):
    return await telegram_auth(request)


@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/webhook")
async def webhook(request: Request):
    update_data = await request.json()
    await process_update(update_data)
    return {"ok": True}