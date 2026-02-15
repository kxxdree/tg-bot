from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = '7193581990:AAHq_chZuYJ4Kq78UcE8_X3XgJz4mOlrVSM'

FORBIDDEN_WORDS = [
    "аниме", 'берсерк', 'битва титанов', 'anime', 'манга', 'ан3ме', 'Aниме', 'aниме', 'aHимe',
    'aнимe', 'манга', 'анимешник', 'анимешн', 'анимешники', 'onime', 'хентай', 'режиссер', 'режиссёр', 'сериал',
    'шоураннер', 'зеро'
]

async def delete_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Проверяем, есть ли сообщение
    if not update.message and not update.edited_message:
        return

    # Определяем, какое сообщение обрабатывать: новое или отредактированное
    message = update.message or update.edited_message

    # Получаем текст сообщения или подпись (если это медиафайл)
    message_text = message.text or message.caption

    # Если это пересланное сообщение, берем его текст или подпись
    if hasattr(message, 'forward_from') or hasattr(message, 'forward_from_chat'):
        if message.text:
            message_text = message.text
        elif message.caption:
            message_text = message.caption
        else:
            return  # Если нет текста или подписи, выходим

    # Если текст отсутствует, выходим
    if not message_text:
        return

    # Проверяем текст на наличие запрещенных слов
    message_text = message_text.lower()
    if any(word in message_text for word in FORBIDDEN_WORDS):
        await message.delete()  # Удаляем сообщение

        # Формируем ответ пользователю
        user = message.from_user
        user_name = user.username if user.username else user.first_name
        user_id = user.id

        mention = f'<a href="tg://user?id={user_id}">{user_name}</a>'
        response_text = f"{mention} извини"

        await context.bot.send_message(
            chat_id=message.chat_id,
            text=response_text,
            parse_mode="HTML"
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Бот встал на защиту очеллы')


def main():
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))

    # Обработчик для новых сообщений
    application.add_handler(MessageHandler(filters.TEXT | filters.CAPTION | filters.FORWARDED, delete_message))

    # Обработчик для отредактированных сообщений
    application.add_handler(
        MessageHandler(filters.UpdateType.EDITED_MESSAGE & (filters.TEXT | filters.CAPTION | filters.FORWARDED),
                       delete_message))

    application.run_polling()


if __name__ == '__main__':
    main()