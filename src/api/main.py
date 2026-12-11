import logging

from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles

from src.api.host.slots import router as host_slot_router
from src.api.user.host_list import router as host_list_router
from src.api.user.book_slots import router as book_slots_router
from src.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

app.mount("/static/avatars", StaticFiles(directory=settings.AVATARS_DIR), check_dir=False, name="static")

app.include_router(host_slot_router, prefix="/api")
app.include_router(host_list_router, prefix="/api")
app.include_router(book_slots_router, prefix="/api")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)
