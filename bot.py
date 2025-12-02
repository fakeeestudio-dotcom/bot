import asyncio
import requests
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from dotenv import load_dotenv      
import os                          

load_dotenv()                       

BOT_TOKEN = os.getenv("BOT_TOKEN")  

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# API
API_CONFIRM = "http://wh25508.web3.maze-tech.ru/includes/handlers/telegram/confirm.php"
API_PROFILE = "http://wh25508.web3.maze-tech.ru/includes/handlers/telegram/profile.php"
API_UNLINK = "http://wh25508.web3.maze-tech.ru/includes/handlers/telegram/unlink.php"
API_BONUS = "http://wh25508.web3.maze-tech.ru/includes/handlers/telegram/bonus.php"

CHANNEL = "@FakeGamesOfficial"



def menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="👤 Профиль", callback_data="profile")
    kb.button(text="🎁 Бонус", callback_data="bonus")
    kb.button(text="ℹ Инфо", callback_data="info")
    kb.button(text="🔓 Отвязать Telegram", callback_data="unlink")
    kb.adjust(1)
    return kb.as_markup()


@dp.message(Command("start"))
async def start_cmd(msg: Message):
    args = msg.text.split(" ", 1)

    if len(args) == 1:
        await msg.answer(
            "👋 Привет! Добро пожаловать в бот Fake Games.",
            reply_markup=menu()
        )
        return

    code = args[1].strip()
    try:
        r = requests.get(API_CONFIRM, params={
            "code": code,
            "tid": msg.from_user.id,
            "user": msg.from_user.username or "none"
        })
        data = r.json()

        if data.get("success"):
            await msg.answer("✅ Аккаунт успешно привязан!", reply_markup=menu())
        else:
            await msg.answer(f"⚠️ {data.get('message')}")
    except:
        await msg.answer("❌ Ошибка на сервере.")


async def replace_message(call: CallbackQuery, text: str):
    try:
        await call.message.delete()
    except:
        pass

    await call.message.answer(text, reply_markup=menu(), parse_mode="Markdown")


@dp.callback_query(F.data == "profile")
async def profile(call: CallbackQuery):
    try:
        r = requests.get(API_PROFILE, params={"tid": call.from_user.id})
        data = r.json()

        if not data.get("success"):
            await replace_message(call, "⚠️ У вас нет привязанного аккаунта.")
            return

        u = data["user"]
        text = (
            f"👤 *Ваш профиль*\n"
            f"🆔 ID: `{u['id']}`\n"
            f"📛 Логин: *{u['username']}*\n"
            f"💰 Баланс: *{u['balance']} ₽*\n"
            f"🛒 Покупок: *{u['purchases']}*"
        )

        await replace_message(call, text)
    except:
        await call.answer("Ошибка!", show_alert=True)



@dp.callback_query(F.data == "info")
async def info(call: CallbackQuery):
    await replace_message(
        call,
        "ℹ *Информация*\n\n"
        "Fake Games — магазин модов, скриптов и лаунчеров.\n"
        "Поддержка: @ManegerFakeStudio\n"
        "Канал: https://t.me/FakeGamesOfficial"
    )


@dp.callback_query(F.data == "bonus")
async def bonus(call: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="🎁 Получить бонус (50₽)", callback_data="get_bonus")
    kb.adjust(1)

    await call.message.edit_text(
        "🎉 *Бонус за подписку*\n\n"
        "Подпишитесь на канал:\n"
        "👉 https://t.me/FakeGamesOfficial\n\n"
        "После подписки нажмите кнопку ниже:",
        reply_markup=kb.as_markup(),
        parse_mode="Markdown"
    )


@dp.callback_query(F.data == "get_bonus")
async def give_bonus(call: CallbackQuery):

    check = requests.get(
        f"https://api.telegram.org/bot{BOT_TOKEN}/getChatMember",
        params={"chat_id": CHANNEL, "user_id": call.from_user.id}
    ).json()

    status = check.get("result", {}).get("status", "")

    if status not in ("member", "administrator", "creator"):
        await call.answer("❗ Вы не подписаны на канал!", show_alert=True)
        return

    r = requests.get(API_BONUS, params={"tid": call.from_user.id})
    data = r.json()

    if data.get("success"):
        await replace_message(
            call,
            "🎉 *Бонус успешно выдан!*\n"
            "💸 +50₽ на баланс."
        )
    else:
        await call.answer(data.get("message"), show_alert=True)



@dp.callback_query(F.data == "unlink")
async def unlink(call: CallbackQuery):
    r = requests.get(API_UNLINK, params={"tid": call.from_user.id})
    data = r.json()

    if data.get("success"):
        await replace_message(call, "🔓 Telegram успешно отвязан.")
    else:
        await call.answer(data.get("message"), show_alert=True)


async def main():
    print("🤖 Бот запущен.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
