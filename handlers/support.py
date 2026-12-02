from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession

from config import cfg
from keyboards import support_categories_kb
from models import Ticket

router = Router()

class TicketForm(StatesGroup):
    waiting_message = State()
    admin_reply = State()

@router.message(F.text == "🆘 Поддержка")
async def support_menu(message: Message):
    await message.answer("Выбери категорию обращения:", reply_markup=support_categories_kb())

@router.callback_query(F.data.startswith("ticket:"))
async def ticket_category(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":")[1]
    await state.update_data(category=category)
    await state.set_state(TicketForm.waiting_message)
    await callback.message.answer("Напиши свой вопрос одним сообщением — я передам его администраторам.")
    await callback.answer()

@router.message(TicketForm.waiting_message)
async def ticket_send(message: Message, state: FSMContext, session: AsyncSession, bot):
    data = await state.get_data()
    category = data.get("category", "other")
    ticket = Ticket(
        user_telegram_id=message.from_user.id,
        category=category,
        message_text=message.text or "(медиа)",
    )
    session.add(ticket)
    await session.commit()

    # Отправляем админам с кнопкой "Ответить"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✍️ Ответить", callback_data=f"reply_ticket:{ticket.id}:{message.from_user.id}")]
    ])
    text = (
        f"🎫 <b>Новый тикет #{ticket.id}</b>\n"
        f"От: <code>{message.from_user.id}</code> (@{message.from_user.username or '—'})\n"
        f"Категория: {category}\n\n{message.text}"
    )
    for admin_id in [cfg.OWNER_ID, cfg.CO_ADMIN_ID]:
        if admin_id:
            try:
                await bot.send_message(admin_id, text, reply_markup=kb, parse_mode="HTML")
            except Exception:
                pass

    await message.answer("✅ Тикет отправлен. Ответ придёт сюда же.")
    await state.clear()

@router.callback_query(F.data.startswith("reply_ticket:"))
async def ticket_reply_start(callback: CallbackQuery, state: FSMContext, is_admin: bool):
    if not is_admin:
        await callback.answer("Нет доступа", show_alert=True)
        return
    _, ticket_id, user_id = callback.data.split(":")
    await state.update_data(ticket_id=ticket_id, user_id=int(user_id))
    await state.set_state(TicketForm.admin_reply)
    await callback.message.answer(f"✍️ Напиши ответ для пользователя <code>{user_id}</code> (Тикет #{ticket_id}):", parse_mode="HTML")
    await callback.answer()

@router.message(TicketForm.admin_reply)
async def ticket_reply_send(message: Message, state: FSMContext, bot):
    data = await state.get_data()
    user_id = data.get("user_id")
    ticket_id = data.get("ticket_id")
    try:
        await bot.send_message(
            user_id,
            f"📨 <b>Ответ по тикету #{ticket_id}</b>\n\n{message.text}",
            parse_mode="HTML"
        )
        await message.answer("✅ Ответ отправлен пользователю.")
    except Exception as e:
        await message.answer(f"❌ Не удалось отправить: {e}")
    await state.clear()
