from fastapi import HTTPException, status


class InvalidInitData(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_401_UNAUTHORIZED, "Недійсні дані авторизації Telegram")


class InitDataExpired(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_401_UNAUTHORIZED, "Сесія застаріла, відкрийте застосунок знову")


class HostOnly(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_403_FORBIDDEN, "Доступно тільки для хостів")


class NotRegistered(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_403_FORBIDDEN, "Спочатку зареєструйтесь у боті")


class SlotNotFound(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_404_NOT_FOUND, "Слот не знайдено")


class OwnSlot(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_403_FORBIDDEN, "Не можна забронювати свій слот")


class SlotOverlap(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_409_CONFLICT, "Слот перетинається з існуючим")


class SlotBooked(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_409_CONFLICT, "Слот уже заброньований, його не можна змінити")


class SlotUnavailable(HTTPException):
    def __init__(self):
        super().__init__(status.HTTP_409_CONFLICT, "Слот вже зайнятий або не існує") 
