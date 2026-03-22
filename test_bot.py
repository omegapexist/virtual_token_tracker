import os
import requests
import asyncio
from dotenv import load_dotenv
from telegram import Bot
from telegram.error import TelegramError

# .env dosyasını yükle
load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
API_URL = os.getenv('API_URL', 'https://api2.virtuals.io/api/virtuals?filters[status]=5&sort[0]=age%3Adesc&sort[1]=createdAt%3Adesc&populate[0]=image&populate[1]=genesis&populate[2]=vibesInfo&populate[3]=creator&pagination[page]=1&pagination[pageSize]=25')

async def main():
    print("🔍 Bot Test Başlatılıyor...\n")

    # 1. .env kontrolü
    print("1️⃣ .env Dosyası Kontrolü:")
    if not TELEGRAM_BOT_TOKEN:
        print(" ❌ TELEGRAM_BOT_TOKEN bulunamadı!")
    else:
        print(f" ✅ TELEGRAM_BOT_TOKEN: {TELEGRAM_BOT_TOKEN[:10]}...")

    if not TELEGRAM_CHAT_ID:
        print(" ❌ TELEGRAM_CHAT_ID bulunamadı!")
    else:
        print(f" ✅ TELEGRAM_CHAT_ID: {TELEGRAM_CHAT_ID}")

    # 2. API kontrolü
    print("\n2️⃣ API Kontrolü:")
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        token_count = len(data.get('data', []))
        print(f" ✅ API çalışıyor - {token_count} token bulundu")
    except Exception as e:
        print(f" ❌ API hatası: {e}")

    # 3. Telegram Bot kontrolü
    print("\n3️⃣ Telegram Bot Kontrolü:")
    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        bot_info = await bot.get_me()
        print(f" ✅ Bot bağlantısı başarılı")
        print(f" 📛 Bot adı: {bot_info.first_name}")
        print(f" 🆔 Bot username: @{bot_info.username}")
    except Exception as e:
        print(f" ❌ Bot bağlantı hatası: {e}")

    # 4. Test mesajı gönderme
    print("\n4️⃣ Test Mesajı Gönderme:")
    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        await bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text="🧪 <b>Test Mesajı</b>\n\nBot çalışıyor! ✅",
            parse_mode='HTML'
        )
        print(f" ✅ Test mesajı gönderildi! Telegram'ını kontrol et.")
    except TelegramError as e:
        print(f" ❌ Mesaj gönderme hatası: {e}")
        print(f" 💡 Chat ID'nin doğru olduğundan emin ol. Bot'a /start komutu gönderdikten sonra tekrar dene.")

    print("\n✅ Test tamamlandı!")

if __name__ == '__main__':
    asyncio.run(main())