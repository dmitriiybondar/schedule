from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.crud.users import create_user, update_full_name, set_role, get_user, delete_user
from src.database.crud.slots import count_upcoming_booked
from src.services.registration import sign_up
from src.services.avatars import save_avatar, delete_avatar
from src.states.user_states import SignUp, ChangeParams
from src.keyboards import get_schedule_keyboard, setup_schedule_keyboard, delete_confirm_keyboard
from src.validators import clean_full_name, normalize_phone
from src.enums import RegActions, UserRole

router = Router()

HOST_ACTIONS = frozenset({RegActions.BECOME_HOST, RegActions.SETUP_SCHEDULE})

@router.message(SignUp.full_name)
async def full_name(message: Message, state: FSMContext):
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
async def contact_success(message: Message, state: FSMContext, session: AsyncSession):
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
async def contact_fail(message: Message):
    await message.answer("Для реєстрації необхідно натиснути кнопку \"Поділитись номером\". Не намагайтесь вводити текст вручну")


@router.message(Command("change_name"))
async def change_name(message: Message, state: FSMContext, session: AsyncSession):
    user_id = message.from_user.id
    
    if not await get_user(session, user_id):
        await message.answer("Спочатку вам необхідно пройти реєстрацію")
        await sign_up(message, state)
        return

    await state.update_data(telegram_id=user_id)
    await state.set_state(ChangeParams.value)
    await message.answer("Введіть нове ім'я")


@router.message(ChangeParams.value)
async def new_full_name(message: Message, state: FSMContext, session: AsyncSession):
    data = await state.get_data()
    telegram_id = data["telegram_id"]
    
    try:
        value = clean_full_name(message.text)
    except ValueError as e:
        await message.answer(str(e))
        return

    await update_full_name(session, telegram_id, value)
    await session.commit()
    await message.answer("Значення успішно змінено")
    await state.clear()


@router.message(Command("become_host"))
async def become_host(message: Message, session: AsyncSession, state: FSMContext):
    user_id = message.from_user.id
    user = await get_user(session, user_id)

    if not user:
        await message.answer("Спочатку вам необхідно пройти реєстрацію")
        await sign_up(message, state, next_action=RegActions.BECOME_HOST)
        return

    if user.role == UserRole.USER:
        await set_role(session, user_id, UserRole.HOST)
        await session.commit()
        await message.answer("Роль успішно змінено")

    else:
        await message.answer("Ви вже і так адмін")


@router.message(Command("delete"))
async def delete_user_cmd(message: Message, session: AsyncSession):
    user = await get_user(session, message.from_user.id)

    if not user:
        await message.answer("Ви ще не зареєстровані")
        return

    text = "Ви впевнені, що хочете видалити акаунт?"

    if user.role == UserRole.HOST:
        booked = await count_upcoming_booked(session, user.telegram_id)
        if booked:
            text += f"\nУ вас {booked} заброньованих записів, вони будуть скасовані"
    
    await message.answer(text, reply_markup=delete_confirm_keyboard())


@router.callback_query(F.data == "delete:yes")
async def delete_confirm(callback: CallbackQuery, session: AsyncSession):
    deleted = await delete_user(session, callback.from_user.id)
    await session.commit()

    if deleted:
        delete_avatar(callback.from_user.id)

    text = "Акаунт успішно видалено" if deleted else "Акаунт вже видалено"
    await callback.message.edit_text(text)
    await callback.answer()

@router.callback_query(F.data == "delete:no")
async def delete_cancel(callback: CallbackQuery):
    await callback.message.edit_text("Видалення скасовано")
    await callback.answer()
