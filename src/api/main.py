import logging

from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles

from src.api.host.slots import router as host_slot_router
from src.api.user.host_list import router as host_list_router
from src.api.user.book_slots import router as book_slots_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

app.mount("/static/avatars", StaticFiles(directory="/app/frontend/img/avatars"), name="static")

app.include_router(host_slot_router, prefix="/api")
app.include_router(host_list_router, prefix="/api")
app.include_router(book_slots_router, prefix="/api")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)

# class BookingRequest(BaseModel):
#     date: str
#     time: str
#     comment: str
#     initData: str


# @app.post("/api/booking")
# async def create_booking(request: BookingRequest):
#     try:
#         web_app_data = safe_parse_webapp_init_data(
#             token=BOT_TOKEN, 
#             init_data=request.initData
#         )
        
#         user_id = web_app_data.user.id
        
#         text = (
#             f"<b>Нове бронювання підтверджено!</b>\n\n"
#             f"📅 Дата: {request.date}\n"
#             f"⏰ Час: {request.time}\n"
#             f"📝 Коментар: {request.comment}"
#         )
        
#         await bot.send_message(chat_id=user_id, text=text, parse_mode="HTML")
#         logger.info(f"Успішне бронювання для юзера {user_id}")
        
#         return {"ok": True, "message": "Бронювання успішне"}
        
#     except ValueError:
#         logger.error("Помилка валідації initData")
#         raise HTTPException(status_code=403, detail="Недійсні дані авторизації Telegram")
        
#     except Exception as e:
#         logger.error(f"Помилка сервера під час бронювання: {e}")
#         raise HTTPException(status_code=500, detail="Внутрішня помилка сервера")
