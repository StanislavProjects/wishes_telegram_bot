import telebot 
import sqlite3
from dotenv import load_dotenv
import os

load_dotenv()

token = os.getenv('TOKEN')
bot = telebot.TeleBot(token)

def init_db():
    conn = sqlite3.connect('piggy_bank.db')
    cursor = conn.cursor()
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS piggy_bank (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            description TEXT NOT NULL
        )'''
    )

    conn.commit()
    conn.close()

@bot.message_handler(commands=['start'])
def send_welcome(message):
    greetings = (
        'Привет! Я бот-копилка.\n'
        'Добавляй желания командой /add <текст>.\n'
        'Смотри список своих желаний через /list.\n'
        'Удаляй определенное желание через /delete <номер желания>.\n'
        'Очищай список желаний через /clear.')

    bot.reply_to(message, greetings)

@bot.message_handler(commands=['add'])
def add_wish(message):
    parts = message.text.split()

    if len(parts) == 1:
        add_error = (
            '\u274C Ошибка!\n'
            'Укажите ваше желание в формате: /add <желание>')
        
        bot.reply_to(message, add_error)
    else:
        user_id = message.from_user.id
        wish_text = ' '.join(parts[1:])

        conn = sqlite3.connect('piggy_bank.db')
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO piggy_bank (user_id, description) VALUES (?, ?)''',
            (user_id, wish_text)
        )
        conn.commit()
        conn.close()

        bot.reply_to(message, '\u2705 Ваше желание успешно добавлено!')

@bot.message_handler(commands=['list'])
def list_wish(message):
    conn = sqlite3.connect('piggy_bank.db')
    cursor = conn.cursor()
    
    user_id = message.from_user.id
    
    cursor.execute(
        "SELECT description FROM piggy_bank WHERE user_id = ?", 
        (user_id,)
    )
    
    wishes = cursor.fetchall()
    conn.close()
    
    if not wishes:
        bot.reply_to(message, "📭 У вас пока нет желаний!")
    else:
        text = "📋 Ваши желания:\n"
        for i, wish in enumerate(wishes, start=1):
            text += f"{i}. {wish[0]}\n"
        bot.reply_to(message, text)

@bot.message_handler(commands=['clear'])
def clear_wishes(message):
    user_id = message.from_user.id

    conn = sqlite3.connect('piggy_bank.db')
    cursor = conn.cursor()
    cursor.execute(
        '''DELETE FROM piggy_bank WHERE user_id=?''',
        (user_id,)
    )
    conn.commit()
    conn.close()

    bot.reply_to(message, '\u2705 Список ваших желаний был успешно очищен!')

@bot.message_handler(commands=['delete'])
def delete_wish(message):

    parts = message.text.split()
    if len(parts) != 2:
        delete_error = (
            '\u274C Ошибка!\n'
            'Укажите номер желания. Пример: /delete 2'
        )
        bot.reply_to(message, delete_error)
        return
    
    try:
        wish_number = int(parts[1])
    except ValueError:
        delete_error2 = (
            '\u274C Ошибка!\n'
            'Номер желания должен быть числом. Пример: /delete 2'
        )
        bot.reply_to(message, delete_error2)
        return
    
    if wish_number <= 0:
        bot.reply_to(message, "❌ Номер должен быть больше 0!")
        return
    
    user_id = message.from_user.id
    conn = sqlite3.connect('piggy_bank.db')
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT id, description FROM piggy_bank WHERE user_id=?",
        (user_id,)
    )
    wishes = cursor.fetchall()
    conn.close()
    
    if not wishes:
        bot.reply_to(message, "📭 У вас нет желаний для удаления!")
        return
    
    if wish_number < 1 or wish_number > len(wishes):
        bot.reply_to(
            message,
            f"❌ Нет желания под номером {wish_number}. У вас {len(wishes)} желаний."
        )
        return
    
    wish_id = wishes[wish_number - 1][0]
    wish_text = wishes[wish_number - 1][1]
    
    conn = sqlite3.connect('piggy_bank.db')
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM piggy_bank WHERE id=?",
        (wish_id,)
    )
    conn.commit()
    conn.close()
    
    bot.reply_to(message, f"✅ Удалено \"{wish_text}\" из ваших желаний!")

init_db()

bot.infinity_polling()