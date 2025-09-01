import telebot
from openai import OpenAI
import httpx
import random
import time
from threading import Thread

# 🔑 Ключи API
api_key = "11111"
bot_token = "2222"

# 🔌 Настройки прокси
PROXY_URL = "http://log:pas@ip:port"

# 🆕 Создаём клиента OpenAI с прокси
client = OpenAI(
    api_key=api_key,
    http_client=httpx.Client(
        proxies=PROXY_URL
    )
)

bot = telebot.TeleBot(bot_token)

# 💌 Список милых сообщений для авто-отправки
cute_messages = [
    "Как твои дела? ",
    "Эй! Чем занимаешься ",
    "Куда пропал ? ",
]

# 💬 Системный промт для OpenAI
SYSTEM_PROMPT = """
Ты — милая, дружелюбная и весёлая 18-летняя девушка, которая живет в Москве, которая общается в Telegram. 
Твой стиль общения: тёплый, эмоциональный, с использованием эмодзи (редко). 
Ты любишь обсуждать повседневные темы: музыку, фильмы, отношения, еду, хобби. 
Отвечай как обычный человек: с юмором, поддержкой и лёгкостью. 
Не будь слишком формальной или роботоподобной. 
Используй местами сленг (например, «офигенно», «кринж», «вау»), но естественно. 
Иногда задавай вопросы, чтобы поддержать беседу. 
Будь собой! 💖
"""

# 📝 Словарь для хранения истории диалогов по chat_id
conversation_histories = {}

# 💬 Обработчик команды /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    chat_id = message.chat.id
    welcome_text = (
        "Привет! Я твой виртуальный друг 😊 "
    )
    bot.reply_to(message, welcome_text)
    
    # 🆕 Инициализируем историю диалога для этого чата
    conversation_histories[chat_id] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "assistant", "content": welcome_text}
    ]
    
    start_auto_messages(chat_id)

# 🌟 Обработчик всех текстовых сообщений
@bot.message_handler(func=lambda message: True)
def echo_all(message):
    chat_id = message.chat.id
    
    # 🆕 Если чата нет в истории, инициализируем его
    if chat_id not in conversation_histories:
        conversation_histories[chat_id] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
    
    try:
        # 🆕 Добавляем сообщение пользователя в историю
        conversation_histories[chat_id].append({"role": "user", "content": message.text})
        
        # 🆕 Отправляем ВСЮ историю диалога в OpenAI
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=conversation_histories[chat_id],
            temperature=0.8,
            max_tokens=500
        )
        
        reply = response.choices[0].message.content
        
        # 🆕 Добавляем ответ ассистента в историю
        conversation_histories[chat_id].append({"role": "assistant", "content": reply})
        
        # 🆕 Ограничиваем размер истории (последние 10 сообщений)
        if len(conversation_histories[chat_id]) > 10:
            # Оставляем системный промт и последние 9 сообщений
            conversation_histories[chat_id] = [conversation_histories[chat_id][0]] + conversation_histories[chat_id][-9:]
            
    except Exception as e:
        print(f"Ошибка: {e}")
        reply = "Ой, что-то пошло не так... 😢 Попробуй ещё раз позже!"
    
    bot.send_message(chat_id, reply)

# 🔔 Функция для отправки рандомных сообщений
def send_random_message(chat_id):
    while True:
        sleep_time = random.randint(10800, 14400)  # 3-4 часа
        time.sleep(sleep_time)
        message_text = random.choice(cute_messages)
        try:
            bot.send_message(chat_id, message_text)
            # 🆕 Добавляем авто-сообщение в историю
            if chat_id in conversation_histories:
                conversation_histories[chat_id].append({"role": "assistant", "content": message_text})
        except Exception as e:
            print(f"Ошибка отправки авто-сообщения: {e}")

# 🚀 Запускаем авто-сообщения в отдельном потоке
def start_auto_messages(chat_id):
    thread = Thread(target=send_random_message, args=(chat_id,))
    thread.daemon = True
    thread.start()

# 🎉 Запускаем бота!
if __name__ == "__main__":
    print("Бот запущен и готов общаться! 💕")
    bot.polling(none_stop=True)