# ربات‌ساز - رباتی که ربات‌های ساده تلگرامی دیگر می‌سازد
# سازنده: امیرعلی فروزان اصل
# پایتون - Python Telegram Bot

import telebot
import json
import os
from telebot import types

import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(BOT_TOKEN)

DATA_FILE = "bot_maker_sessions.json"

def load_sessions():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_sessions(s):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(s, f, ensure_ascii=False, indent=2)

sessions = load_sessions()

# ========================= قالب‌های آماده ربات =========================

TEMPLATE_ECHO = '''# {bot_name}
# ساخته شده با ربات‌ساز - سازنده: امیرعلی فروزان اصل

import telebot

bot = telebot.TeleBot("{token}")

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "{welcome_text}")

@bot.message_handler(func=lambda m: True)
def echo(message):
    bot.reply_to(message, message.text)

if __name__ == "__main__":
    print("{bot_name} شروع شد...")
    bot.infinity_polling()
'''

TEMPLATE_FAQ = '''# {bot_name}
# ساخته شده با ربات‌ساز - سازنده: امیرعلی فروزان اصل

import telebot

bot = telebot.TeleBot("{token}")

FAQ = {faq_dict}

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "{welcome_text}\n\nسوال خود را بپرسید یا /list را بزنید.")

@bot.message_handler(commands=['list'])
def list_questions(message):
    text = "❓ سوالات متداول:\n\n" + "\n".join(f"- {{q}}" for q in FAQ.keys())
    bot.reply_to(message, text)

@bot.message_handler(func=lambda m: True)
def answer(message):
    for q, a in FAQ.items():
        if q in message.text:
            bot.reply_to(message, a)
            return
    bot.reply_to(message, "متوجه نشدم! /list را بزنید تا سوالات را ببینید.")

if __name__ == "__main__":
    print("{bot_name} شروع شد...")
    bot.infinity_polling()
'''

TEMPLATE_MENU = '''# {bot_name}
# ساخته شده با ربات‌ساز - سازنده: امیرعلی فروزان اصل

import telebot
from telebot import types

bot = telebot.TeleBot("{token}")

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for btn in {menu_buttons}:
        markup.add(types.KeyboardButton(btn))
    bot.send_message(message.chat.id, "{welcome_text}", reply_markup=markup)

@bot.message_handler(func=lambda m: True)
def handle_menu(message):
    responses = {menu_responses}
    reply = responses.get(message.text, "گزینه نامعتبر است.")
    bot.reply_to(message, reply)

if __name__ == "__main__":
    print("{bot_name} شروع شد...")
    bot.infinity_polling()
'''

# ========================= گفتگوی ساخت ربات =========================

@bot.message_handler(commands=['start'])
def start(message):
    text = """
🪄 *ربات‌ساز*

من رباتی هستم که برای شما ربات‌های ساده تلگرامی دیگر می‌سازم!
فقط کافیست دستور بزنید و من کد پایتون آماده تحویل بدهم.

📌 *دستورات:*
/new_echo - ساخت ربات اکو (تکرار پیام)
/new_faq - ساخت ربات پرسش و پاسخ
/new_menu - ساخت ربات منوی دکمه‌ای
/mybots - لیست ربات‌های ساخته‌شده شما

👨‍💻 سازنده: *امیرعلی فروزان اصل*
    """
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

@bot.message_handler(commands=['new_echo'])
def new_echo_start(message):
    msg = bot.send_message(message.chat.id, "🤖 اسم ربات جدیدتان را بنویسید:")
    bot.register_next_step_handler(msg, get_echo_name)

def get_echo_name(message):
    bot_name = message.text
    msg = bot.send_message(message.chat.id, "🔑 توکن ربات جدید را از @BotFather بگیرید و اینجا بفرستید:")
    bot.register_next_step_handler(msg, get_echo_token, bot_name)

def get_echo_token(message, bot_name):
    token = message.text
    msg = bot.send_message(message.chat.id, "💬 پیام خوشامدگویی ربات چه باشد؟")
    bot.register_next_step_handler(msg, finish_echo, bot_name, token)

def finish_echo(message, bot_name, token):
    welcome = message.text
    code = TEMPLATE_ECHO.format(bot_name=bot_name, token=token, welcome_text=welcome)
    
    user_id = str(message.from_user.id)
    sessions.setdefault(user_id, [])
    sessions[user_id].append({"name": bot_name, "type": "echo"})
    save_sessions(sessions)
    
    with open("generated_bot.py", "w", encoding="utf-8") as f:
        f.write(code)
    
    with open("generated_bot.py", "rb") as f:
        bot.send_document(message.chat.id, f, caption=f"✅ ربات «{bot_name}» ساخته شد!\n\nکافیست فایل را دانلود کرده و با دستور:\npython generated_bot.py\nاجرا کنید.\n\n👨‍💻 سازنده: امیرعلی فروزان اصل")
    
    os.remove("generated_bot.py")

@bot.message_handler(commands=['new_faq'])
def new_faq_start(message):
    msg = bot.send_message(message.chat.id, "🤖 اسم ربات پرسش‌وپاسخ را بنویسید:")
    bot.register_next_step_handler(msg, get_faq_name)

def get_faq_name(message):
    bot_name = message.text
    msg = bot.send_message(message.chat.id, "🔑 توکن ربات جدید را بفرستید:")
    bot.register_next_step_handler(msg, get_faq_token, bot_name)

def get_faq_token(message, bot_name):
    token = message.text
    msg = bot.send_message(
        message.chat.id,
        "❓ سوالات و جواب‌ها را به این شکل بفرستید (هر خط یک سوال=جواب):\n\nقیمت چنده=۱۰۰ هزار تومان\nساعت کاری=۹ تا ۵"
    )
    bot.register_next_step_handler(msg, finish_faq, bot_name, token)

def finish_faq(message, bot_name, token):
    lines = message.text.strip().split("\n")
    faq = {}
    for line in lines:
        if "=" in line:
            q, a = line.split("=", 1)
            faq[q.strip()] = a.strip()
    
    code = TEMPLATE_FAQ.format(
        bot_name=bot_name, token=token,
        welcome_text=f"سلام! به {bot_name} خوش آمدید.",
        faq_dict=json.dumps(faq, ensure_ascii=False)
    )
    
    user_id = str(message.from_user.id)
    sessions.setdefault(user_id, [])
    sessions[user_id].append({"name": bot_name, "type": "faq"})
    save_sessions(sessions)
    
    with open("generated_bot.py", "w", encoding="utf-8") as f:
        f.write(code)
    with open("generated_bot.py", "rb") as f:
        bot.send_document(message.chat.id, f, caption=f"✅ ربات پرسش‌وپاسخ «{bot_name}» ساخته شد!\n👨‍💻 سازنده: امیرعلی فروزان اصل")
    os.remove("generated_bot.py")

@bot.message_handler(commands=['new_menu'])
def new_menu_start(message):
    msg = bot.send_message(message.chat.id, "🤖 اسم ربات منودار را بنویسید:")
    bot.register_next_step_handler(msg, get_menu_name)

def get_menu_name(message):
    bot_name = message.text
    msg = bot.send_message(message.chat.id, "🔑 توکن ربات جدید را بفرستید:")
    bot.register_next_step_handler(msg, get_menu_token, bot_name)

def get_menu_token(message, bot_name):
    token = message.text
    msg = bot.send_message(
        message.chat.id,
        "🔘 دکمه‌ها و پاسخ‌شان را بفرستید (هر خط: دکمه=پاسخ):\n\nدرباره ما=ما یک فروشگاه هستیم\nتماس=۰۹۱۲۰۰۰۰۰۰۰"
    )
    bot.register_next_step_handler(msg, finish_menu, bot_name, token)

def finish_menu(message, bot_name, token):
    lines = message.text.strip().split("\n")
    menu = {}
    for line in lines:
        if "=" in line:
            btn, resp = line.split("=", 1)
            menu[btn.strip()] = resp.strip()
    
    code = TEMPLATE_MENU.format(
        bot_name=bot_name, token=token,
        welcome_text=f"سلام! به {bot_name} خوش آمدید. یکی از گزینه‌ها را انتخاب کنید:",
        menu_buttons=json.dumps(list(menu.keys()), ensure_ascii=False),
        menu_responses=json.dumps(menu, ensure_ascii=False)
    )
    
    user_id = str(message.from_user.id)
    sessions.setdefault(user_id, [])
    sessions[user_id].append({"name": bot_name, "type": "menu"})
    save_sessions(sessions)
    
    with open("generated_bot.py", "w", encoding="utf-8") as f:
        f.write(code)
    with open("generated_bot.py", "rb") as f:
        bot.send_document(message.chat.id, f, caption=f"✅ ربات منودار «{bot_name}» ساخته شد!\n👨‍💻 سازنده: امیرعلی فروزان اصل")
    os.remove("generated_bot.py")

@bot.message_handler(commands=['mybots'])
def my_bots(message):
    user_id = str(message.from_user.id)
    bots_list = sessions.get(user_id, [])
    if not bots_list:
        bot.reply_to(message, "📋 شما هنوز رباتی نساخته‌اید.")
        return
    text = "🤖 *ربات‌های ساخته‌شده شما:*\n\n"
    for b in bots_list:
        text += f"• {b['name']} ({b['type']})\n"
    text += "\n👨‍💻 سازنده: *امیرعلی فروزان اصل*"
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

if __name__ == "__main__":
    print("🪄 ربات‌ساز شروع شد...")
    print("👨‍💻 سازنده: امیرعلی فروزان اصل")
    bot.infinity_polling()
