import telebot
import json
import os

TOKEN = "8828734019:AAFnjys2Wgs6kLVal_V1t6dDzfpEhInhmgM"

bot = telebot.TeleBot(TOKEN)

FILE = "ratings.json"

# загрузка рейтингов
if os.path.exists(FILE):
    with open(FILE, "r", encoding="utf-8") as f:
        ratings = json.load(f)
else:
    ratings = {}

# последние нормальные сообщения
last_users = {}

# сохранение
def save():
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(ratings, f)

@bot.message_handler(content_types=['text'])
def handle(message):

    chat_id = str(message.chat.id)

    # сохраняем только ОБЫЧНЫЕ сообщения
    if message.text not in ["+", "-"]:

        last_users[chat_id] = {
            "user": message.from_user,
            "text": message.text
        }

    # ====================
    # ПЛЮС
    # ====================

    if message.text == "+":

        target_user = None

        # если ответом
        if message.reply_to_message:

            # нельзя плюсовать плюс/минус
            if message.reply_to_message.text in ["+", "-"]:
                return

            target_user = message.reply_to_message.from_user

        # если обычный +
        elif chat_id in last_users:

            target_user = last_users[chat_id]["user"]

        if target_user:

            # нельзя плюсовать себя
            if target_user.id == message.from_user.id:
                return

            user_id = str(target_user.id)
            name = target_user.first_name

            ratings[user_id] = ratings.get(user_id, 0) + 1

            save()

            bot.send_message(
                message.chat.id,
                f"⭐ {name} получил +1\n"
                f"Рейтинг: {ratings[user_id]}"
            )

    # ====================
    # МИНУС
    # ====================

    elif message.text == "-":

        target_user = None

        # если ответом
        if message.reply_to_message:

            # нельзя минусовать плюс/минус
            if message.reply_to_message.text in ["+", "-"]:
                return

            target_user = message.reply_to_message.from_user

        # если обычный -
        elif chat_id in last_users:

            target_user = last_users[chat_id]["user"]

        if target_user:

            # нельзя минусовать себя
            if target_user.id == message.from_user.id:
                return

            user_id = str(target_user.id)
            name = target_user.first_name

            ratings[user_id] = ratings.get(user_id, 0) - 1

            save()

            bot.send_message(
                message.chat.id,
                f"💀 {name} получил -1\n"
                f"Рейтинг: {ratings[user_id]}"
            )

# ====================
# РЕЙТИНГ
# ====================

@bot.message_handler(commands=['rating'])
def rating(message):

    if not ratings:
        bot.send_message(message.chat.id, "Рейтинг пуст")
        return

    text = "🏆 Рейтинг:\n\n"

    sorted_users = sorted(
        ratings.items(),
        key=lambda x: x[1],
        reverse=True
    )

    for user_id, score in sorted_users:

        text += f"ID {user_id}: {score}\n"

    bot.send_message(message.chat.id, text)

print("BOT STARTED")

bot.infinity_polling(none_stop=True)
