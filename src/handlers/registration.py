from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.crud.users import create_user
from src.services.avatars import save_avatar
from src.states.user_states import SignUp
from src.keyboards import get_schedule_keyboard, setup_schedule_keyboard
from src.validators import clean_full_name, normalize_phone
from src.enums import RegActions, UserRole

router = Router()

HOST_ACTIONS = frozenset({RegActions.BECOME_HOST, RegActions.SETUP_SCHEDULE})


@router.message(SignUp.full_name)
async def full_name(message: Message, state: FSMContext) -> None:
    try:
         name = clean_full_name(message.text)
    except ValueError as e:
        await message.answer(str(e))
        return

    button = KeyboardButton(text="Поділитись номером", request_contact=True)
    contact_keyboard = ReplyKeyboardMarkup(
        keyboard=[[button]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await state.update_data(full_name=name)
    await state.set_state(SignUp.phone_number)
    await message.answer("Надайте свій номер телефону", reply_markup=contact_keyboard)


@router.message(SignUp.phone_number, F.contact)
async def contact_success(message: Message, state: FSMContext, session: AsyncSession) -> None:
    if message.contact.user_id != message.from_user.id:
        await message.answer("Надішліть, будь ласка, свій номер кнопкою \"Поділитись номером\"")
        return

    try:
        phone = normalize_phone(message.contact.phone_number)
    except ValueError as e:
        await message.answer(str(e))
        return

    data = await state.get_data()
    telegram_id = int(data["telegram_id"])
    username = data["username"]
    full_name = data["full_name"]
    next_action = data["next_action"]
    avatar = await save_avatar(message.bot, telegram_id)

    role = UserRole.HOST if next_action in HOST_ACTIONS else UserRole.USER

    created = await create_user(session, telegram_id, username, full_name, phone, role, avatar)
    await session.commit()
    await state.clear()

    remove_keyboard = ReplyKeyboardRemove()

    if not created:
        await message.answer("Ви вже зареєстровані", reply_markup=remove_keyboard)
        return

    if next_action == RegActions.OPEN_SCHEDULE:
        await message.answer("Реєстрація успішно завершена", reply_markup=remove_keyboard)
        await message.answer("Забронювати час", reply_markup=get_schedule_keyboard())

    elif next_action == RegActions.BECOME_HOST:
        await message.answer("Акаунт успішно створено та надано роль адміна", reply_markup=remove_keyboard)

    elif next_action == RegActions.SETUP_SCHEDULE:
        await message.answer("Акаунт успішно створено", reply_markup=remove_keyboard)
        await message.answer("Налаштувати графік", reply_markup=setup_schedule_keyboard())
    
    else:
        await message.answer("Реєстрація завершена", reply_markup=remove_keyboard)
    

@router.message(SignUp.phone_number)
async def contact_fail(message: Message) -> None:
    await message.answer("Для реєстрації необхідно натиснути кнопку \"Поділитись номером\". Не намагайтесь вводити текст вручну")
