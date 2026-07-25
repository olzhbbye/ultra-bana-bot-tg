import telebot

# Токен от @BotFather
TOKEN = '8787424254:AAE_Ht8K7RIHRmpnJ_nNQAmGWQyezKxFLgk'

# Твой ID в Telegram (куда будут приходить сообщения)
ADMIN_ID = 8557202861

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start_cmd(message):
    bot.send_message(
        message.chat.id, 
        "Привет! Отправь мне текст, фото или видео, и я анонимно передам это в предложку."
    )

@bot.message_handler(content_types=['text', 'photo', 'video', 'document', 'voice'])
def forward_anonymous(message):
    try:
        # Скопировать сообщение администратору без указания первоисточника
        bot.copy_message(
            chat_id=ADMIN_ID,
            from_chat_id=message.chat.id,
            message_id=message.message_id
        )
        
        # Уведомить пользователя
        bot.reply_to(message, "✅ Ваше сообщение анонимно отправлено администраторам!")
    except Exception as e:
        bot.reply_to(message, "❌ Не удалось отправить сообщение. Попробуйте позже.")

if __name__ == '__main__':
    print("Бот запущен и готов к работе...")
    bot.infinity_polling()
