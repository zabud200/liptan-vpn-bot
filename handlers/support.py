from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession

from config import load_config
from keyboards import support_categories_kb
from models import Ticket

router = Router()
cfg = load_config()

class TicketForm(StatesGroup):
    waiting_message = State()

@router.message(F.text == "🆘 Поддержка")
async def support_menu(message: Message):
    await message.answer("Выбери категорию обращения:", reply_markup=support_categories_kb())

@router.callback_query(F.data.startswith("ticket:"))
async def ticket_category(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":")[1]
    await state.update_data(category=category)
    await state.set_state(TicketForm.waiting_message)
    await callback.message.answer("Напиши свой вопрос одним сообщением — я передам его в поддержку.")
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

    try:
        await bot.send_message(
            cfg.support_chat_id,
            f"🎫 <b>Тикет #{ticket.id}</b>\n"
            f"От: <code>{message.from_user.id}</code> (@{message.from_user.username or '—'})\n"
            f"Категория: {category}\n\n{message.text}",
            parse_mode="HTML",
        )
    except Exception:
        await message.answer("⚠️ Не удалось передать тикет. Попробуй позже.")
        await state.clear()
        return

    await message.answer("✅ Тикет отправлен. Ответ придёт сюда же.")
    await state.clear()

# Ответ админа реплаем в чате поддержки → пользователю в ЛС
@router.message(F.chat.id == cfg.support_chat_id, F.reply_to_message)
async def admin_reply(message: Message, bot):
    replied = message.reply_to_message
    if not replied or not replied.text or "Тикет #" not in replied.text:
        return
    import re
    m = re.search(r"Тикет #(\d+)", replied.text)
    if not m:
        return
    ticket_id = int(m.group(1))
    # В реальном проекте: найти тикет в БД, получить user_telegram_id
    # Здесь упрощённо — ID пользователя был в первом сообщении, его можно парсить.
    # Для production лучше хранить привязку ticket_id → user_id в БД и брать оттуда.
    await message.reply("✅ Ответ отправлен пользователю (заглушка: в реальной версии — через БД).")
