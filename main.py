import telebot
from telebot import types

TOKEN = '8787424254:AAE_Ht8K7RIHRmpnJ_nNQAmGWQyezKxFLgk'
ADMIN_ID = 8787424254  # Твой Telegram ID числом

bot = telebot.TeleBot(TOKEN)

# Главное меню с кнопками
def main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_anon = types.KeyboardButton("🤫 Написать анонимно")
    btn_help = types.KeyboardButton("❓ Хелп / Помощь")
    markup.add(btn_anon, btn_help)
    return markup

@bot.message_handler(commands=['start'])
def start_cmd(message):
    bot.send_message(
        message.chat.id,
        "Привет! Это бот-предложка.\nВыбери нужный раздел в меню ниже 👇",
        reply_markup=main_keyboard()
    )

# Обработка нажатия на кнопки
@bot.message_handler(func=lambda message: message.text in ["🤫 Написать анонимно", "❓ Хелп / Помощь"])
def handle_menu_buttons(message):
    if message.text == "🤫 Написать анонимно":
        bot.send_message(
            message.chat.id,
            "Напиши команду /send и через пробел твой текст или медиа.\n"
            "Пример: `/send Всем привет, опубликовайте этот пост!`\n\n"
            "🔒 *Ваше сообщение передается полностью анонимно!*",
            
        )
    elif message.text == "❓ Хелп / Помощь":
        bot.send_message(
            message.chat.id,
            "ℹ️ *Справка по боту:*\n\n"
            "1. Чтобы отправить пост, нажми кнопку «Написать анонимно».\n"
            "2. Напиши команду `/send` и твой текст.\n"
            "3. Администраторы получат пост и опубликуют его в канале!",
            
        )

# Отправка сообщения через команду /send
@bot.message_handler(commands=['send'])
# Отправка сообщения через команду /send
@bot.message_handler(commands=['send'])
def handle_send_command(message):
    # Получаем текст после команды /send
    user_text = message.text[5:].strip()
    
    if not user_text:
        bot.reply_to(
            message, 
            "⚠️ Вы не ввели текст! Напишите: /send ваш текст"
        )
        return

    # Собираем данные пользователя без Markdown-разметки (чтобы не было ошибок из-за имён)
    user = message.from_user
    first_name = user.first_name or ""
    last_name = user.last_name or ""
    full_name = f"{first_name} {last_name}".strip()
    username = f"@{user.username}" if user.username else "Нет юзернейма"
    
    user_info = (
        f"📩 Новое сообщение в предложку!\n"
        f"👤 От: {full_name}\n"
        f"🏷 Username: {username}\n"
        f"🆔 ID: {user.id}\n"
        f"-----------------------------\n"
        f"💬 Текст: {user_text}"
    )

    try:
        # Отправляем админу обычный текст без parse_mode
        bot.send_message(ADMIN_ID, user_info)
        
        # Пользователю пишем, что всё ушло анонимно
        bot.reply_to(
            message, 
            "🔒 Ваше сообщение анонимно отправлено администраторам!"
        )
    except Exception as e:
        print(f"Ошибка отправки: {e}")
        bot.reply_to(message, "❌ Не удалось отправить сообщение. Попробуйте позже.")

    # Собираем данные пользователя для админа
    user = message.from_user
    username = f"@{user.username}" if user.username else "Нет юзернейма"
    user_info = (
        f"📩 *Новое сообщение в предложку!*\n"
        f"👤 *От:* {user.first_name} {user.last_name or ''}\n"
        f"🏷 *Username:* {username}\n"
        f"🆔 *ID:* `{user.id}`\n"
        f"-----------------------------\n"
        f"💬 *Текст:* {user_text}"
    )

    try:
        # Отправляем админу полный отчет с данными отправителя
        bot.send_message(ADMIN_ID, user_info, parse_mode="Markdown")
        
        # Пользователю пишем, что всё ушло анонимно
        bot.reply_to(
            message, 
            "🔒 *Ваше сообщение анонимно отправлено администраторам!*", 
            parse_mode="Markdown"
        )
    except Exception as e:
        bot.reply_to(message, "❌ Не удалось отправить сообщение. Попробуйте позже.")

if __name__ == '__main__':
    print("Бот запущен...")
    bot.infinity_polling()
