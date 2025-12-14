import telebot
import base64
import os
from io import BytesIO
from PIL import Image

from config import TOKEN
from logic import FusionBrainAPI

bot = telebot.TeleBot(TOKEN)


# 1. Хэндлер /start и /help
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.send_message(
        message.chat.id,
        "👋 Привет!\n\n"
        "Я бот для генерации изображений 🖼️\n"
        "Просто отправь мне текстовое описание, и я создам картинку по твоему запросу."
    )


@bot.message_handler(func=lambda message: True)
def generate_image(message):
    prompt = message.text

    # 2. Сообщение «Генерирую картинку..»
    status_msg = bot.send_message(message.chat.id, "🎨 Генерирую картинку...")
    
    # 3. Делаем вид, что бот печатает
    bot.send_chat_action(message.chat.id, 'typing')

    api = FusionBrainAPI(
        'https://api-key.fusionbrain.ai/',
        'F3D63347F8BED648F1549016AFE78DE0',
        '78113036B75C7D8C10BF985F1A7C3033'
    )

    pipeline_id = api.get_pipeline()
    uuid = api.generate(prompt, pipeline_id)
    files = api.check_generation(uuid)[0]

    # Декодируем Base64
    decoded_data = base64.b64decode(files)
    image = Image.open(BytesIO(decoded_data))

    # Сохраняем изображение
    output_path = f"image_{message.chat.id}.png"
    image.save(output_path)

    # Отправляем фото
    with open(output_path, 'rb') as img:
        bot.send_photo(message.chat.id, img)

    # 4. Удаляем сообщение «Генерирую картинку..»
    bot.delete_message(message.chat.id, status_msg.message_id)

    # 5. Удаляем файл с компьютера
    os.remove(output_path)


if __name__ == '__main__':
    bot.polling(none_stop=True)

