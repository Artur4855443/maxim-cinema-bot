import asyncio
import logging
import os
from aiohttp import web
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("maxim-cinema")

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Set TELEGRAM_BOT_TOKEN in the hosting service environment.")

MENU = ReplyKeyboardMarkup(
    [["🎬 Создать сцену", "🖼 Оживить фото"], ["❔ Помощь"]],
    resize_keyboard=True,
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🎬 Добро пожаловать в Maxim Cinema!\n\n"
        "Я помогу подготовить сцену для нашего сериала. "
        "Пока доступен приём фотографий и промтов; видеогенератор подключим отдельно.",
        reply_markup=MENU,
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Отправь фотографию персонажа, затем напиши, что должно произойти в кадре.\n"
        "Сейчас бот принимает материалы и помогает организовать сцены, "
        "но ещё не генерирует видео."
    )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    photo = update.message.photo[-1]
    context.user_data["last_photo_file_id"] = photo.file_id
    await update.message.reply_text(
        "Фото получил! Теперь отправь описание движения или сцены. "
        "Пока сохраняю фото в рамках этого диалога; генерация видео ещё не подключена."
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text or ""
    if text == "❔ Помощь":
        await help_command(update, context)
    elif text in ("🎬 Создать сцену", "🖼 Оживить фото"):
        await update.message.reply_text("Отправь фото Максима, а затем описание сцены.")
    else:
        await update.message.reply_text(
            "Описание сцены получил. Следующий этап — подключить видеомодель. "
            "Пока ролик автоматически не создаётся."
        )

async def health(request: web.Request) -> web.Response:
    return web.json_response({"status": "ok", "service": "maxim-cinema-bot"})

async def main() -> None:
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    server = web.Application()
    server.router.add_get("/", health)
    server.router.add_get("/healthz", health)
    runner = web.AppRunner(server)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", "10000")))
    await site.start()

    await application.initialize()
    await application.start()
    await application.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    log.info("Maxim Cinema bot is running.")

    try:
        await asyncio.Event().wait()
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()
        await runner.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
