import os
import logging
from telegram import Update, InlineQueryResultCachedAudio, InlineQueryResultArticle, InputTextMessageContent
from telegram.ext import Application, CommandHandler, InlineQueryHandler, ContextTypes, CallbackQueryHandler
from telegram.constants import ParseMode

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TOKEN = "8017137460:AAEJ65eB8kX2kPI2KRsn3m8J-V4M21OkiQs"
AUDIO_DIR = "audio_files"

# Словарь с доступными аудиофайлами
AUDIO_FILES = {
    "обеме": {"file": "ex.ogg", "title": "обеме", "performer": "Исполнитель 1", "file_id": None},
    "Ну ты заебал": {"file": "Ну ты заебал.mp3", "title": "Ну ты заебал", "performer": "Исполнитель 2", "file_id": None},
    "Ты Петух": {"file": "Ты Петух.mp3", "title": "Ты Петух", "performer": "Исполнитель 3", "file_id": None},
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот для прослушивания аудио.\n\n"
        "Вот что я умею:\n"
        "- Используйте /list чтобы увидеть все доступные аудиофайлы\n"
        "- В группах упомяните меня @botbotbotgfdfbot и выберите аудио из списка\n"
        "- Используйте /upload_all для загрузки всех аудиофайлов (только для администратора)"
    )

async def list_audios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "Доступные аудиофайлы:\n\n"
    for name, info in AUDIO_FILES.items():
        status = "✅" if info["file_id"] else "❌"
        text += f"{status} {info['title']} - {info['performer']} (код: {name})\n"
    
    await update.message.reply_text(text)

async def upload_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Проверяем, является ли пользователь администратором
    # Здесь нужно добавить проверку прав, если необходимо
    
    await update.message.reply_text("Начинаю загрузку аудиофайлов...")
    
    for name, info in AUDIO_FILES.items():
        audio_path = os.path.join(AUDIO_DIR, info["file"])
        
        if os.path.exists(audio_path):
            try:
                # Загружаем файл и получаем file_id
                with open(audio_path, 'rb') as audio_file:
                    message = await context.bot.send_audio(
                        chat_id=update.effective_chat.id,
                        audio=audio_file,
                        title=info["title"],
                        performer=info["performer"]
                    )
                
                # Сохраняем file_id для использования в инлайн-режиме
                AUDIO_FILES[name]["file_id"] = message.audio.file_id
                logger.info(f"Загружено аудио: {name}, file_id: {AUDIO_FILES[name]['file_id']}")
                
            except Exception as e:
                logger.error(f"Ошибка при загрузке {name}: {str(e)}")
                await update.message.reply_text(f"Ошибка при загрузке {name}: {str(e)}")
        else:
            logger.warning(f"Файл не найден: {audio_path}")
            await update.message.reply_text(f"Файл не найден: {audio_path}")
    
    await update.message.reply_text("Загрузка завершена!")

async def inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.inline_query.query
    results = []
    
    # Если file_id еще не получены, отправляем сообщение об ошибке
    if not any(info["file_id"] for info in AUDIO_FILES.values()):
        results.append(
            InlineQueryResultArticle(
                id="error",
                title="Аудиофайлы не загружены",
                input_message_content=InputTextMessageContent(
                    "Администратор должен сначала загрузить аудиофайлы с помощью команды /upload_all"
                ),
                description="Нажмите здесь для получения информации"
            )
        )
    else:
        # Если запрос пустой, показываем все аудио
        if not query:
            for name, info in AUDIO_FILES.items():
                if info["file_id"]:
                    results.append(
                        InlineQueryResultCachedAudio(
                            id=name,
                            audio_file_id=info["file_id"],
                            caption=f"{info['title']} - {info['performer']}"
                        )
                    )
        else:
            # Фильтруем аудио по запросу
            for name, info in AUDIO_FILES.items():
                if info["file_id"] and (query.lower() in name.lower() or 
                                        query.lower() in info["title"].lower() or 
                                        query.lower() in info["performer"].lower()):
                    results.append(
                        InlineQueryResultCachedAudio(
                            id=name,
                            audio_file_id=info["file_id"],
                            caption=f"{info['title']} - {info['performer']}"
                        )
                    )
    
    # Ограничиваем количество результатов
    results = results[:50]
    
    try:
        await update.inline_query.answer(results, cache_time=0)
    except Exception as e:
        logger.error(f"Ошибка в inline_query: {str(e)}")

async def error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Ошибка: {context.error}")

def main():
    # Создаем папку для аудио, если её нет
    if not os.path.exists(AUDIO_DIR):
        os.makedirs(AUDIO_DIR)
        logger.info(f"Создана папка {AUDIO_DIR}. Добавьте туда аудиофайлы.")
    
    # Проверяем наличие аудиофайлов
    for name, info in AUDIO_FILES.items():
        audio_file = info["file"]
        if not os.path.exists(os.path.join(AUDIO_DIR, audio_file)):
            logger.warning(f"Файл {audio_file} отсутствует в папке {AUDIO_DIR}")
    
    # Создаем приложение
    application = Application.builder().token(TOKEN).build()

    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("list", list_audios))
    application.add_handler(CommandHandler("upload_all", upload_all))
    application.add_handler(InlineQueryHandler(inline_query))
    
    # Обработчик ошибок
    application.add_error_handler(error)

    # Запускаем бота
    logger.info("Бот запущен...")
    application.run_polling()

if __name__ == "__main__":
    main()