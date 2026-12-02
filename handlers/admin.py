from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from keyboards import admin_menu_kb
from models import User, Subscription, Ticket, PaymentRecord

router = Router()

@router.message(Command("admin"))
async def admin_panel(message: Message, is_admin: bool):
    if not is_admin:
        await message.answer("⛔ Нет доступа.")
        return
    await message.answer("⚙️ <b>Админ-панель</b>", reply_markup=admin_menu_kb(is_admin), parse_mode="HTML")

@router.callback_query(F.data == "adm:stats")
async def stats(callback: CallbackQuery, session: AsyncSession, is_admin: bool):
    if not is_admin:
        await callback.answer("Нет доступа", show_alert=True)
        return
    users = await session.scalar(select(func.count(User.id)))
    active = await session.scalar(
        select(func.count(Subscription.id)).where(Subscription.is_active == True)
    )
    tickets_open = await session.scalar(select(func.count(Ticket.id)).where(Ticket.is_closed == False))
    text = (
        f"📊 <b>Статистика</b>\n\n"
        f"👥 Всего пользователей: {users}\n"
        f"✅ Активных подписок: {active}\n"
        f"🎫 Открытых тикетов: {tickets_open}"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=admin_menu_kb(is_admin))
    await callback.answer()

@router.callback_query(F.data == "adm:users")
async def users_list(callback: CallbackQuery, session: AsyncSession, is_admin: bool):
    if not is_admin:
        await callback.answer("Нет доступа", show_alert=True)
        return
    users = (await session.scalars(select(User).limit(20))).all()
    text = "👥 <b>Последние 20 пользователей</b>\n\n" + "\n".join(
        f"<code>{u.telegram_id}</code> — @{u.username or '—'}" for u in users
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=admin_menu_kb(is_admin))
    await callback.answer()

@router.callback_query(F.data == "adm:grant")
async def grant_access(callback: CallbackQuery, is_owner: bool):
    if not is_owner:
        await callback.answer("Только владелец может выдавать доступ", show_alert=True)
        return
    await callback.message.answer("🎟 Выдача доступа: введи Telegram ID пользователя.")
    await callback.answer()

@router.callback_query(F.data == "adm:broadcast")
async def broadcast(callback: CallbackQuery, is_owner: bool):
    if not is_owner:
        await callback.answer("Рассылка доступна только владельцу", show_alert=True)
        return
    await callback.message.answer("📢 Рассылка: отправь текст объявления (заглушка — будет в финальной версии).")
    await callback.answer()
