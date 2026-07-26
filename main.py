import os
import threading
from flask import Flask
import telebot
from telebot import types

# Фейковый веб-сервер для поддержки Web Service на Render
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is alive!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

# --- НАСТРОЙКА БОТА ---
TOKEN = '8895495119:AAG64bXcmS_yN9F1JPa06oF59TY4t5iFuNs'
ADMIN_ID = 8895495119  # Укажи свой Telegram ID числом

bot = telebot.TeleBot(TOKEN)

bot.remove_webhook()

# Хранилище состояний пользователей
# waiting_for_post: {user_id: True} — ждем пост от пользователя
# admin_reply: {ADMIN_ID: target_user_id} — админ пишет ответ
user_states = {}

# --- КЛАВИАТУРЫ ---
def main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_send = types.KeyboardButton("🤫 Написать в предложку")
    btn_rules = types.KeyboardButton("📜 Правила публикации")
    btn_help = types.KeyboardButton("❓ Хелп / Помощь")
    markup.add(btn_send)
    markup.add(btn_rules, btn_help)
    return markup

def admin_reply_keyboard(user_id):
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("💬 Ответить автору", callback_data=f"reply_{user_id}")
    markup.add(btn)
    return markup

# --- СТАРТ И МЕНЮ ---
@bot.message_handler(commands=['start'])
def start_cmd(message):
    bot.send_message(
        message.chat.id,
        "Привет! Это анонимный бот-предложка.\n"
        "Выбери нужную кнопку в меню ниже 👇",
        reply_markup=main_keyboard()
    )

# --- АКТИВАЦИЯ РЕЖИМА ОТПРАВКИ (КОМАНДА /send ИЛИ КНОПКА) ---
@bot.message_handler(commands=['send'])
@bot.message_handler(func=lambda message: message.text == "🤫 Написать в предложку")
def request_post_input(message):
    user_states[message.chat.id] = "waiting_for_post"
    bot.send_message(
        message.chat.id,
        "✍️ **Отправь следующим сообщением текст или фото**, которое хочешь предложить.\n\n"
        "🔒 *Оно будет передано администраторам анонимно!*",
        parse_mode="Markdown"
    )

# --- ИНФОРМАЦИОННЫЕ КНОПКИ ---
@bot.message_handler(func=lambda message: message.text in ["📜 Правила публикации", "❓ Хелп / Помощь"])
def handle_info_buttons(message):
    if message.text == "📜 Правила публикации":
        bot.send_message(
            message.chat.id,
            "📜 *Правила предложки:*\n\n"
            "1. Без спама, мата и оскорблений.\n"
            "2. Сообщение должно быть осмысленным.\n"
            "3. Админ оставляет за собой право редактировать пост перед публикацией.",
            parse_mode="Markdown"
        )
    elif message.text == "❓ Хелп / Помощь":
        bot.send_message(
            message.chat.id,
            "ℹ️ *Как предложить пост:*\n\n"
            "1. Нажми кнопку «🤫 Написать в предложку» или отправь команду `/send`.\n"
            "2. Следующим сообщением пришли текст или картинку.\n"
            "3. Бот передаст твое сообщение администратору!",
            parse_mode="Markdown"
        )

# --- ОБРАБОТКА И ОТПРАВКА ПОСТА АДМИНУ ---
@bot.message_handler(
    func=lambda msg: user_states.get(msg.chat.id) == "waiting_for_post",
    content_types=['text', 'photo']
)
def process_user_post(message):
    # Сбрасываем статус ожидания
    user_states.pop(message.chat.id, None)

    user = message.from_user
    first_name = user.first_name or ""
    last_name = user.last_name or ""
    full_name = f"{first_name} {last_name}".strip()
    username = f"@{user.username}" if user.username else "Нет юзернейма"
    
    post_text = message.caption if message.photo else message.text

    info_header = (
        f"📩 НОВОЕ ПРЕДЛОЖЕНИЕ!\n"
        f"👤 От: {full_name}\n"
        f"🏷 Username: {username}\n"
        f"🆔 ID: {user.id}\n"
        f"-----------------------------\n"
        f"💬 Текст: {post_text if post_text else '[Сообщение с фото без подписи]'}"
    )

    try:
        if message.photo:
            photo_id = message.photo[-1].file_id
            bot.send_photo(
                ADMIN_ID, 
                photo_id, 
                caption=info_header, 
                reply_markup=admin_reply_keyboard(user.id)
            )
        else:
            bot.send_message(
                ADMIN_ID, 
                info_header, 
                reply_markup=admin_reply_keyboard(user.id)
            )
        
        bot.reply_to(message, "🔒 Ваше сообщение анонимно отправлено администраторам!")

    except Exception as e:
        print(f"Ошибка при отправке: {e}")
        bot.reply_to(message, "❌ Не удалось отправить сообщение. Попробуйте позже.")

# --- ОБРАБОТКА КНОПКИ «ОТВЕТИТЬ» У АДМИНА ---
@bot.callback_query_handler(func=lambda call: call.data.startswith('reply_'))
def handle_reply_callback(call):
    if call.from_user.id != ADMIN_ID:
        return
    
    target_user_id = call.data.split('_')[1]
    user_states[f"admin_reply_{ADMIN_ID}"] = target_user_id
    
    bot.send_message(ADMIN_ID, f"✍️ Введите ответ для пользователя (ID: {target_user_id}):")
    bot.answer_callback_query(call.id)

# --- ОТПРАВКА ОТВЕТА АДМИНА ПОЛЬЗОВАТЕЛЮ ---
@bot.message_handler(func=lambda message: message.chat.id == ADMIN_ID and f"admin_reply_{ADMIN_ID}" in user_states)
def send_admin_reply(message):
    target_user_id = user_states.pop(f"admin_reply_{ADMIN_ID}", None)
    
    if target_user_id:
        try:
            bot.send_message(
                target_user_id, 
                f"💬 *Ответ от администрации канала:*\n\n{message.text}",
                parse_mode="Markdown"
            )
            bot.send_message(ADMIN_ID, "✅ Ответ успешно доставлен пользователю!")
        except Exception as e:
            bot.send_message(ADMIN_ID, f"❌ Не удалось доставить ответ. Ошибка: {e}")

if __name__ == '__main__':
    # Запуск фейкового Flask-сервера для Render
    threading.Thread(target=run_flask, daemon=True).start()
    print("Бот успешно запущен!")
    bot.infinity_polling()
