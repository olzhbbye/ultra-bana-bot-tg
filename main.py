import telebot
from telebot import types

TOKEN = '8787424254:AAE_Ht8K7RIHRmpnJ_nNQAmGWQyezKxFLgk'
ADMIN_ID = 8787424254  # Вставь свой Telegram ID (числом)

bot = telebot.TeleBot(TOKEN)

# Временное хранилище для режимов ожидания (например, когда админ отвечает пользователю)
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

@bot.message_handler(commands=['stats'])
def stats_cmd(message):
    if message.chat.id == ADMIN_ID:
        bot.send_message(ADMIN_ID, "📊 *Бот работает стабильно и готов к приему предложений!*", parse_mode="Markdown")

# --- ОБРАБОТКА КНОПОК МЕНЮ ---
@bot.message_handler(func=lambda message: message.text in ["🤫 Написать в предложку", "📜 Правила публикации", "❓ Хелп / Помощь"])
def handle_menu_buttons(message):
    if message.text == "🤫 Написать в предложку":
        bot.send_message(
            message.chat.id,
            "Чтобы отправить новость, текст или фото, используй команду /send\n\n"
            "📌 *Примеры:*\n"
            "• `/send Срочная новость! В городе открыли новый парк...`\n"
            "• Прикрепи фото и напиши подпись: `/send Оцените арт`\n\n"
            "🔒 *Ваше сообщение отправляется анонимно!*"
        )
    elif message.text == "📜 Правила публикации":
        bot.send_message(
            message.chat.id,
            "📜 *Правила предложки:*\n\n"
            "1. Без спама и оскорблений.\n"
            "2. Сообщение должно содержать осмысленный текст.\n"
            "3. Администрация оставляет за собой право редактировать орфографию."
        )
    elif message.text == "❓ Хелп / Помощь":
        bot.send_message(
            message.chat.id,
            "ℹ️ *Справка:*\n"
            "Все предложенные посты проходят модерацию.\n"
            "Формат отправки: `/send текст сообщения`"
        )

# --- ПРИЕМ ПРЕДЛОЖЕНИЙ (ТЕКСТ И ФОТО) ---
@bot.message_handler(commands=['send'], content_types=['text', 'photo'])
def handle_send_command(message):
    # Извлекаем текст после команды /send
    caption_or_text = message.caption if message.photo else message.text
    
    if not caption_or_text:
        bot.reply_to(message, "⚠️ Вы не ввели текст! Напишите: /send ваш текст")
        return

    # Очищаем от самой команды
    user_text = caption_or_text.replace('/send', '', 1).strip()
    
    if len(user_text) < 5 and not message.photo:
        bot.reply_to(message, "⚠️ Сообщение слишком короткое! Напишите подробнее (минимум 5 символов).")
        return

    user = message.from_user
    full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
    username = f"@{user.username}" if user.username else "Нет юзернейма"
    
    # Шаблон карточки для админа (без сырого Markdown, чтобы не крашился)
    info_header = (
        f"📩 НОВОЕ ПРЕДЛОЖЕНИЕ!\n"
        f"👤 От: {full_name}\n"
        f"🏷 Username: {username}\n"
        f"🆔 ID: {user.id}\n"
        f"-----------------------------\n"
        f"💬 Текст: {user_text if user_text else '[Только фото]'}"
    )

    try:
        # Если отправили фото
        if message.photo:
            photo_id = message.photo[-1].file_id
            bot.send_photo(
                ADMIN_ID, 
                photo_id, 
                caption=info_header, 
                reply_markup=admin_reply_keyboard(user.id)
            )
        # Если только текст
        else:
            bot.send_message(
                ADMIN_ID, 
                info_header, 
                reply_markup=admin_reply_keyboard(user.id)
            )
        
        bot.reply_to(message, "🔒 Ваше сообщение анонимно отправлено администраторам!")

    except Exception as e:
        print(f"Ошибка при отправке админу: {e}")
        bot.reply_to(message, "❌ Не удалось отправить сообщение. Попробуйте позже.")

# --- ОБРАБОТКА КНОПКИ «ОТВЕТИТЬ» У АДМИНА ---
@bot.callback_query_handler(func=lambda call: call.data.startswith('reply_'))
def handle_reply_callback(call):
    if call.from_user.id != ADMIN_ID:
        return
    
    target_user_id = call.data.split('_')[1]
    user_states[ADMIN_ID] = target_user_id
    
    bot.send_message(ADMIN_ID, f"✍️ Введите ответ для пользователя (ID: {target_user_id}):")
    bot.answer_callback_query(call.id)

# --- ПЕРЕСЫЛКА ОТВЕТА АДМИНА ПОЛЬЗОВАТЕЛЮ ---
@bot.message_handler(func=lambda message: message.chat.id == ADMIN_ID and ADMIN_ID in user_states)
def send_admin_reply(message):
    target_user_id = user_states.pop(ADMIN_ID, None)
    
    if target_user_id:
        try:
            bot.send_message(
                target_user_id, 
                f"💬 *Ответ от администрации канала:*\n\n{message.text}"
            )
            bot.send_message(ADMIN_ID, "✅ Ответ успешно доставлен пользователю!")
        except Exception as e:
            bot.send_message(ADMIN_ID, f"❌ Не удалось доставить ответ. Возможно, пользователь заблокировал бота.\nОшибка: {e}")

if __name__ == '__main__':
    print("Бот успешно запущен!")
    bot.infinity_polling()
