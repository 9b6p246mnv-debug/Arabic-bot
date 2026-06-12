#!/usr/bin/env python3
"""
🌙 Бот для изучения арабского языка для детей
Требования: pip install python-telegram-bot gTTS
"""

import os
import logging
import random
from io import BytesIO
from gtts import gTTS
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes, MessageHandler, filters
)

# ============================
# НАСТРОЙКИ
# ============================
BOT_TOKEN = "8820436643:AAFIXPm7VYdbGATvaCW1sm5WqREqZBKg1Sc"  # Замените на токен от @BotFather

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============================
# ДАННЫЕ: АРАБСКИЙ АЛФАВИТ
# ============================
ALPHABET = [
    {"letter": "ا", "name": "Алиф",  "sound": "А",  "example": "أَسَد",  "example_ru": "Лев"},
    {"letter": "ب", "name": "Ба",    "sound": "Б",  "example": "بَيْت",  "example_ru": "Дом"},
    {"letter": "ت", "name": "Та",    "sound": "Т",  "example": "تُفَّاح","example_ru": "Яблоко"},
    {"letter": "ث", "name": "Са",    "sound": "С",  "example": "ثَعْلَب","example_ru": "Лиса"},
    {"letter": "ج", "name": "Джим",  "sound": "ДЖ", "example": "جَمَل",  "example_ru": "Верблюд"},
    {"letter": "ح", "name": "Ха",    "sound": "Х",  "example": "حِصَان", "example_ru": "Лошадь"},
    {"letter": "خ", "name": "Ха",    "sound": "Х",  "example": "خُبْز",  "example_ru": "Хлеб"},
    {"letter": "د", "name": "Даль",  "sound": "Д",  "example": "دُبّ",   "example_ru": "Медведь"},
    {"letter": "ذ", "name": "Заль",  "sound": "З",  "example": "ذِئْب",  "example_ru": "Волк"},
    {"letter": "ر", "name": "Ра",    "sound": "Р",  "example": "رُمَّان","example_ru": "Гранат"},
    {"letter": "ز", "name": "Зай",   "sound": "З",  "example": "زَيْتُون","example_ru": "Олива"},
    {"letter": "س", "name": "Син",   "sound": "С",  "example": "سَمَكَة","example_ru": "Рыба"},
    {"letter": "ش", "name": "Шин",   "sound": "Ш",  "example": "شَمْس",  "example_ru": "Солнце"},
    {"letter": "ص", "name": "Сад",   "sound": "С",  "example": "صَقْر",  "example_ru": "Сокол"},
    {"letter": "ض", "name": "Дад",   "sound": "Д",  "example": "ضِفْدَع","example_ru": "Лягушка"},
    {"letter": "ط", "name": "Та",    "sound": "Т",  "example": "طَاوُوس","example_ru": "Павлин"},
    {"letter": "ظ", "name": "За",    "sound": "З",  "example": "ظَبْي",  "example_ru": "Газель"},
    {"letter": "ع", "name": "Айн",   "sound": "А",  "example": "عَيْن",  "example_ru": "Глаз"},
    {"letter": "غ", "name": "Гайн",  "sound": "Г",  "example": "غَزَال", "example_ru": "Газель"},
    {"letter": "ف", "name": "Фа",    "sound": "Ф",  "example": "فِيل",   "example_ru": "Слон"},
    {"letter": "ق", "name": "Каф",   "sound": "К",  "example": "قَمَر",  "example_ru": "Луна"},
    {"letter": "ك", "name": "Каф",   "sound": "К",  "example": "كِتَاب", "example_ru": "Книга"},
    {"letter": "ل", "name": "Лям",   "sound": "Л",  "example": "لَيْل",  "example_ru": "Ночь"},
    {"letter": "م", "name": "Мим",   "sound": "М",  "example": "مَاء",   "example_ru": "Вода"},
    {"letter": "ن", "name": "Нун",   "sound": "Н",  "example": "نَجْمَة","example_ru": "Звезда"},
    {"letter": "ه", "name": "Ха",    "sound": "Х",  "example": "هِلَال", "example_ru": "Полумесяц"},
    {"letter": "و", "name": "Вав",   "sound": "В",  "example": "وَرْد",  "example_ru": "Роза"},
    {"letter": "ي", "name": "Йа",    "sound": "Й",  "example": "يَد",    "example_ru": "Рука"},
]

# ============================
# ДАННЫЕ: СЛОВА ПО ТЕМАМ
# ============================
WORDS = {
    "🐾 Животные": [
        {"ar": "أَسَد",   "ru": "Лев",      "sound": "asad"},
        {"ar": "قِطَّة",  "ru": "Кошка",    "sound": "qitta"},
        {"ar": "كَلْب",   "ru": "Собака",   "sound": "kalb"},
        {"ar": "فِيل",    "ru": "Слон",     "sound": "fil"},
        {"ar": "أَرْنَب", "ru": "Заяц",     "sound": "arnab"},
        {"ar": "سَمَكَة", "ru": "Рыба",     "sound": "samaka"},
    ],
    "🎨 Цвета": [
        {"ar": "أَحْمَر", "ru": "Красный",  "sound": "ahmar"},
        {"ar": "أَزْرَق", "ru": "Синий",    "sound": "azraq"},
        {"ar": "أَخْضَر", "ru": "Зелёный",  "sound": "akhdar"},
        {"ar": "أَصْفَر", "ru": "Жёлтый",   "sound": "asfar"},
        {"ar": "أَبْيَض", "ru": "Белый",    "sound": "abyad"},
        {"ar": "أَسْوَد", "ru": "Чёрный",   "sound": "aswad"},
    ],
    "🔢 Цифры": [
        {"ar": "وَاحِد",  "ru": "Один",     "sound": "wahid"},
        {"ar": "اِثْنَان","ru": "Два",      "sound": "ithnan"},
        {"ar": "ثَلَاثَة","ru": "Три",      "sound": "thalatha"},
        {"ar": "أَرْبَعَة","ru": "Четыре",  "sound": "arba'a"},
        {"ar": "خَمْسَة", "ru": "Пять",     "sound": "khamsa"},
        {"ar": "عَشَرَة", "ru": "Десять",   "sound": "ashra"},
    ],
    "🍎 Еда": [
        {"ar": "تُفَّاح", "ru": "Яблоко",   "sound": "tuffah"},
        {"ar": "مَوْز",   "ru": "Банан",    "sound": "mawz"},
        {"ar": "خُبْز",   "ru": "Хлеб",     "sound": "khubz"},
        {"ar": "حَلِيب",  "ru": "Молоко",   "sound": "halib"},
        {"ar": "مَاء",    "ru": "Вода",     "sound": "ma"},
        {"ar": "عَسَل",   "ru": "Мёд",      "sound": "asal"},
    ],
    "🌙 Исламские слова": [
        {"ar": "بِسْمِ اللَّه", "ru": "Именем Аллаха", "sound": "bismillah"},
        {"ar": "الحَمْدُ لِلّه","ru": "Хвала Аллаху",  "sound": "alhamdulillah"},
        {"ar": "اَللَّه",       "ru": "Аллах",          "sound": "allah"},
        {"ar": "صَلَاة",        "ru": "Намаз/Молитва",  "sound": "salat"},
        {"ar": "قُرْآن",        "ru": "Коран",          "sound": "quran"},
        {"ar": "مَسْجِد",       "ru": "Мечеть",         "sound": "masjid"},
    ],
}

# ============================
# ХРАНЕНИЕ ОЧКОВ
# ============================
user_scores = {}  # {user_id: {"stars": 0, "streak": 0, "quiz_answer": ""}}

def get_user(user_id):
    if user_id not in user_scores:
        user_scores[user_id] = {"stars": 0, "streak": 0, "quiz_answer": "", "quiz_topic": ""}
    return user_scores[user_id]

# ============================
# ГЕНЕРАЦИЯ АУДИО
# ============================
def generate_audio(text: str, lang: str = "ar") -> BytesIO:
    tts = gTTS(text=text, lang=lang, slow=True)
    audio_buffer = BytesIO()
    tts.write_to_fp(audio_buffer)
    audio_buffer.seek(0)
    return audio_buffer

# ============================
# КОМАНДЫ
# ============================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("🔤 Алфавит", callback_data="menu_alphabet")],
        [InlineKeyboardButton("📚 Слова по темам", callback_data="menu_words")],
        [InlineKeyboardButton("🎮 Викторина", callback_data="menu_quiz")],
        [InlineKeyboardButton("⭐ Мои звёздочки", callback_data="menu_stars")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"🌙 *Ассаляму алейкум, {user.first_name}!*\n\n"
        "Добро пожаловать в бот изучения арабского языка!\n\n"
        "Выбери, что хочешь делать:",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *Команды:*\n"
        "/start — Главное меню\n"
        "/alphabet — Алфавит\n"
        "/words — Слова по темам\n"
        "/quiz — Викторина\n"
        "/stars — Мои звёздочки\n"
        "/help — Помощь",
        parse_mode="Markdown"
    )

# ============================
# ГЛАВНОЕ МЕНЮ
# ============================
async def main_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "menu_alphabet":
        await show_alphabet_menu(query)
    elif data == "menu_words":
        await show_words_menu(query)
    elif data == "menu_quiz":
        await show_quiz(query, context)
    elif data == "menu_stars":
        await show_stars(query)
    elif data == "back_main":
        keyboard = [
            [InlineKeyboardButton("🔤 Алфавит", callback_data="menu_alphabet")],
            [InlineKeyboardButton("📚 Слова по темам", callback_data="menu_words")],
            [InlineKeyboardButton("🎮 Викторина", callback_data="menu_quiz")],
            [InlineKeyboardButton("⭐ Мои звёздочки", callback_data="menu_stars")],
        ]
        await query.edit_message_text(
            "🌙 *Главное меню*\n\nВыбери, что хочешь делать:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# ============================
# АЛФАВИТ
# ============================
async def show_alphabet_menu(query):
    # Показываем буквы кнопками (4 в ряд)
    buttons = []
    row = []
    for i, letter_data in enumerate(ALPHABET):
        row.append(InlineKeyboardButton(
            letter_data["letter"],
            callback_data=f"letter_{i}"
        ))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")])

    await query.edit_message_text(
        "🔤 *Арабский алфавит*\n\nНажми на букву — услышишь её!",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons)
    )

async def letter_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    idx = int(query.data.split("_")[1])
    letter_data = ALPHABET[idx]

    # Отправляем информацию о букве
    text = (
        f"*{letter_data['letter']}*  —  {letter_data['name']}\n\n"
        f"🔊 Звук: **{letter_data['sound']}**\n"
        f"📝 Пример: {letter_data['example']} — {letter_data['example_ru']}"
    )

    keyboard = [
        [InlineKeyboardButton("🔊 Слушать букву", callback_data=f"audio_letter_{idx}")],
        [InlineKeyboardButton("🔊 Слушать слово-пример", callback_data=f"audio_example_{idx}")],
        [InlineKeyboardButton("◀️ Назад к алфавиту", callback_data="menu_alphabet")],
    ]

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def audio_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("🎵 Генерирую аудио...")

    parts = query.data.split("_")
    audio_type = parts[1]  # "letter" или "example"
    idx = int(parts[2])
    letter_data = ALPHABET[idx]

    if audio_type == "letter":
        text_to_speak = letter_data["letter"]
        caption = f"🔊 Буква: {letter_data['letter']} ({letter_data['name']})"
    else:
        text_to_speak = letter_data["example"]
        caption = f"🔊 Слово: {letter_data['example']} — {letter_data['example_ru']}"

    audio = generate_audio(text_to_speak)
    await context.bot.send_voice(
        chat_id=query.message.chat_id,
        voice=audio,
        caption=caption
    )

# ============================
# СЛОВА ПО ТЕМАМ
# ============================
async def show_words_menu(query):
    keyboard = []
    for topic in WORDS.keys():
        keyboard.append([InlineKeyboardButton(topic, callback_data=f"topic_{topic}")])
    keyboard.append([InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")])

    await query.edit_message_text(
        "📚 *Слова по темам*\n\nВыбери тему:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def topic_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    topic = query.data.replace("topic_", "")
    words = WORDS.get(topic, [])

    keyboard = []
    for i, word in enumerate(words):
        keyboard.append([InlineKeyboardButton(
            f"{word['ar']}  —  {word['ru']}",
            callback_data=f"word_{topic}_{i}"
        )])
    keyboard.append([InlineKeyboardButton("◀️ Назад к темам", callback_data="menu_words")])

    await query.edit_message_text(
        f"*{topic}*\n\nНажми на слово — услышишь произношение!",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def word_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("🎵 Генерирую аудио...")

    parts = query.data.split("_", 2)
    topic = parts[1]
    word_idx = int(parts[2])
    word = WORDS[topic][word_idx]

    audio = generate_audio(word["ar"])
    await context.bot.send_voice(
        chat_id=query.message.chat_id,
        voice=audio,
        caption=f"🔊 *{word['ar']}*  —  {word['ru']}",
        parse_mode="Markdown"
    )

# ============================
# ВИКТОРИНА
# ============================
async def show_quiz(query, context):
    # Выбираем случайную тему и слово
    topic = random.choice(list(WORDS.keys()))
    words = WORDS[topic]
    correct = random.choice(words)

    # 3 неправильных варианта
    wrong_words = [w for w in words if w["ar"] != correct["ar"]]
    if len(wrong_words) < 3:
        for other_topic in WORDS.values():
            for w in other_topic:
                if w["ar"] != correct["ar"] and w not in wrong_words:
                    wrong_words.append(w)
                if len(wrong_words) >= 3:
                    break
            if len(wrong_words) >= 3:
                break

    options = [correct] + random.sample(wrong_words, 3)
    random.shuffle(options)

    # Сохраняем правильный ответ
    user = get_user(query.from_user.id)
    user["quiz_answer"] = correct["ru"]
    user["quiz_topic"] = topic

    keyboard = []
    for opt in options:
        keyboard.append([InlineKeyboardButton(opt["ru"], callback_data=f"quiz_{opt['ru']}")])
    keyboard.append([InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")])

    await query.edit_message_text(
        f"🎮 *Викторина!*\n\n"
        f"Что означает это слово?\n\n"
        f"*{correct['ar']}*\n\n"
        f"Выбери правильный ответ:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def quiz_answer_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    answer = query.data.replace("quiz_", "")
    user = get_user(query.from_user.id)
    correct_answer = user.get("quiz_answer", "")

    if answer == correct_answer:
        user["stars"] += 1
        user["streak"] += 1
        stars = user["stars"]
        streak = user["streak"]

        result_text = (
            f"✅ *Правильно! Молодец!*\n\n"
            f"⭐ У тебя теперь: *{stars}* звёздочек!\n"
            f"🔥 Серия правильных ответов: *{streak}*"
        )
    else:
        user["streak"] = 0
        result_text = (
            f"❌ *Неправильно...*\n\n"
            f"Правильный ответ: *{correct_answer}*\n\n"
            f"Не расстраивайся, попробуй ещё раз! 💪"
        )

    keyboard = [
        [InlineKeyboardButton("🎮 Ещё вопрос!", callback_data="menu_quiz")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")],
    ]

    await query.edit_message_text(
        result_text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ============================
# ЗВЁЗДОЧКИ
# ============================
async def show_stars(query):
    user = get_user(query.from_user.id)
    stars = user["stars"]
    streak = user["streak"]

    if stars == 0:
        medal = "🌱 Начинающий"
    elif stars < 10:
        medal = "🥉 Ученик"
    elif stars < 25:
        medal = "🥈 Знаток"
    elif stars < 50:
        medal = "🥇 Мастер"
    else:
        medal = "👑 Чемпион арабского!"

    keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")]]

    await query.edit_message_text(
        f"⭐ *Твои достижения!*\n\n"
        f"🏅 Уровень: *{medal}*\n"
        f"⭐ Звёздочек: *{stars}*\n"
        f"🔥 Серия: *{streak}* правильных подряд\n\n"
        f"Продолжай учиться! 💪",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ============================
# ЗАПУСК БОТА
# ============================
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Команды
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("alphabet", lambda u, c: u.message.reply_text("Используй /start")))

    # Колбэки
    app.add_handler(CallbackQueryHandler(letter_callback, pattern=r"^letter_\d+$"))
    app.add_handler(CallbackQueryHandler(audio_callback, pattern=r"^audio_(letter|example)_\d+$"))
    app.add_handler(CallbackQueryHandler(topic_callback, pattern=r"^topic_"))
    app.add_handler(CallbackQueryHandler(word_callback, pattern=r"^word_"))
    app.add_handler(CallbackQueryHandler(quiz_answer_callback, pattern=r"^quiz_"))
    app.add_handler(CallbackQueryHandler(main_menu_callback))

    print("🌙 Бот запущен! Нажми Ctrl+C для остановки.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
