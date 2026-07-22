from pydantic import BaseModel
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_telegram_id
from src.database.crud.slots import get_slots

router = APIRouter()

router.get("/api")
async def show_slots():
    pass