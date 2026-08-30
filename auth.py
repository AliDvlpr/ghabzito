import hashlib
import hmac
import json
from urllib.parse import parse_qs, urlparse
from fastapi import Request, HTTPException, Depends
from fastapi.responses import RedirectResponse
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME")
WEBAPP_URL = os.getenv("WEBAPP_URL", "http://localhost:8000")


def verify_telegram_auth(data: dict) -> bool:
    if not BOT_TOKEN:
        return False
    
    check_hash = data.pop("hash", None)
    if not check_hash:
        return False
    
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret_key = hashlib.sha256(BOT_TOKEN.encode()).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    
    return hmac.compare_digest(calculated_hash, check_hash)


def get_current_user(request: Request):
    return request.session.get("user")


async def telegram_auth(request: Request):
    query_params = dict(request.query_params)
    
    if not verify_telegram_auth(query_params):
        raise HTTPException(status_code=401, detail="Invalid Telegram authentication")
    
    user_data = {
        "id": query_params.get("id"),
        "first_name": query_params.get("first_name", ""),
        "last_name": query_params.get("last_name", ""),
        "username": query_params.get("username", ""),
        "photo_url": query_params.get("photo_url", ""),
    }
    
    request.session["user"] = user_data
    return RedirectResponse(url="/")