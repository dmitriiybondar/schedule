from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.crud.users import get_user
from src.database.models import UserRole
from src.handlers.user import sign_up
from src.enums import RegActions

class HostCheckMiddleware(BaseMiddleware):
    async def __call__(
            self, 
            handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]], 
            event: Message, 
            data: Dict[str, Any]
    ) -> Any:
        
        session: AsyncSession = data["session"]
        state: FSMContext = data["state"]

        user = await get_user(session, event.from_user.id)

        if not user:
            await event.answer("Для початку необхідно зареєструватись")
            await sign_up(event, state, next_action=RegActions.SETUP_SCHEDULE)
            return
                
            
        if user.role != UserRole.HOST:
            await event.answer("Щоб налаштувати розклад треба змінити статус акаунту. Використайте команду /become_host")
            return
            
        return await handler(event, data)
        