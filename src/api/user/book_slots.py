from pydantic import BaseModel, field_validator
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.validators import clean_comment
from src.api.dependencies import get_telegram_id
from src.database.connection import get_db
from src.database.crud.users import get_user
from src.database.crud.slots import book_slot

router = APIRouter(prefix="/slots", tags=["user"])

class BookingInfo(BaseModel):
    comment: str | None = None

    @field_validator("comment")
    @classmethod
    def validate_comment(cls, value: str | None) -> str | None:
        return clean_comment(value)


@router.post("/{slot_id}/booking")
async def create_booking(slot_id: int, data: BookingInfo, session: AsyncSession = Depends(get_db), user_id: int = Depends(get_telegram_id)):
    user = await get_user(session, user_id)
    if not user:
        raise HTTPException(status_code=403, detail="Спочатку зареєструйтесь у боті")

    is_booked = await book_slot(session, slot_id, user_id, data.comment)
    if not is_booked:
        raise HTTPException(status_code=409, detail="Слот вже зайнятий або не існує")

    await session.commit()
    return {"ok": True}