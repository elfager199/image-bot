import telebot
from rembg import remove
from PIL import Image, ImageEnhance
import io
import os
from flask import Flask
import threading

# --- ضع الـ Token الخاص بك هنا ---
TOKEN = '8642386701:AAGoGc5U5wg7rNdqiXN6TWKowasbIvOHX58'
bot = telebot.TeleBot(TOKEN)

# --- إنشاء موقع وهمي للسيرفر ---
app = Flask(__name__)

@app.route('/')
def index():
    return "البوت يعمل بنجاح! (Bot is running)"

# --- وظائف البوت لمعالجة الصور ---
def process_image(input_data):
    output_data = remove(input_data)
    img = Image.open(io.BytesIO(output_data)).convert("RGBA")
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.15)
    max_dim = max(img.width, img.height)
    square_size = int(max_dim * 1.15)
    white_bg = Image.new('RGB', (square_size, square_size), (255, 255, 255))
    paste_x = (square_size - img.width) // 2
    paste_y = (square_size - img.height) // 2
    white_bg.paste(img, (paste_x, paste_y), img)
    output_stream = io.BytesIO()
    white_bg.save(output_stream, format='JPEG', quality=95)
    output_stream.seek(0)
    return output_stream

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "أهلاً بك! ابعتلي أي صورة، وهشيلك الخلفية وأخليها بيضاء ومربعة (1x1).")

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    try:
        bot.reply_to(message, "جاري معالجة الصورة، ثواني بس...")
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        processed_image_stream = process_image(downloaded_file)
        bot.send_photo(message.chat.id, processed_image_stream)
    except Exception as e:
        bot.reply_to(message, f"عذراً، حدثت مشكلة: {e}")

# --- دالة تشغيل البوت ---
def run_bot():
    print("جاري تشغيل البوت...")
    bot.polling(none_stop=True)

# --- تشغيل الموقع والبوت معاً ---
if __name__ == "__main__":
    # تشغيل البوت في مسار منفصل عشان مايوقفش الموقع
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.start()
    
    # تشغيل الموقع الوهمي بالبورت اللي بيحدده السيرفر
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)