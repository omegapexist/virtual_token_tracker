import os
import time
import requests
import asyncio
from datetime import datetime
from dotenv import load_dotenv
from telegram import Bot
from telegram.error import TelegramError

# .env dosyasını yükle
load_dotenv()

# Konfigürasyon
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
API_URL = os.getenv('API_URL', 'https://api2.virtuals.io/api/virtuals?filters[status]=5&sort[0]=age%3Adesc&sort[1]=createdAt%3Adesc&populate[0]=image&populate[1]=genesis&populate[2]=vibesInfo&populate[3]=creator&pagination[page]=1&pagination[pageSize]=25')
CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '30')) # saniye cinsinden

# Görülen token ID'lerini sakla
seen_token_ids = set()

def fetch_tokens():
    """API'den token listesini çek"""
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get('data', [])
    except Exception as e:
        print(f"API hatası: {e}")
        return []

def format_token_message(token):
    """Token bilgilerini formatla"""
    name = token.get('name', 'N/A')
    pre_token = token.get('preToken', 'N/A')
    pre_token_pair = token.get('preTokenPair', '')
    
    # Defined.fi linkini oluştur
    defined_link = ""
    if pre_token_pair:
        # preTokenPair'i lowercase yap
        pair_lower = pre_token_pair.lower()
        defined_link = f"https://www.defined.fi/base/{pair_lower}?quoteToken=token0&cache=269c5"
    
    message = f"🆕 <b>Yeni Token Bulundu!</b>\n\n"
    message += f"📛 <b>İsim:</b> {name}\n"
    message += f"🔗 <b>PreToken:</b> <code>{pre_token}</code>\n"
    
    if defined_link:
        message += f"📊 <b>Defined.fi:</b> {defined_link}\n"
    
    message += f"\n⏰ <i>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>"
    
    return message

async def send_telegram_message(bot, message):
    """Telegram'a mesaj gönder"""
    try:
        await bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text=message,
            parse_mode='HTML',
            disable_web_page_preview=False
        )
        print(f"✅ Mesaj gönderildi: {datetime.now()}")
    except TelegramError as e:
        print(f"❌ Telegram hatası: {e}")

async def check_new_tokens(bot):
    """Yeni tokenleri kontrol et"""
    tokens = fetch_tokens()
    
    if not tokens:
        print(f"⚠️ Token listesi alınamadı: {datetime.now()}")
        return
    
    new_tokens = []
    for token in tokens:
        token_id = token.get('id')
        if token_id and token_id not in seen_token_ids:
            seen_token_ids.add(token_id)
            new_tokens.append(token)
    
    # Yeni tokenleri bildir (en yeni olanlar önce)
    for token in new_tokens:
        message = format_token_message(token)
        await send_telegram_message(bot, message)
        await asyncio.sleep(1) # Rate limit için kısa bekleme
    
    if new_tokens:
        print(f"✅ {len(new_tokens)} yeni token bulundu: {datetime.now()}")
    else:
        print(f"ℹ️ Yeni token yok: {datetime.now()}")

async def main():
    """Ana fonksiyon"""
    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN bulunamadı!")
        return
    
    if not TELEGRAM_CHAT_ID:
        print("❌ TELEGRAM_CHAT_ID bulunamadı!")
        return
    
    # Bot'u başlat
    bot = Bot(token=TELEGRAM_BOT_TOKEN)
    
    # İlk kontrol - mevcut tokenleri görülenler listesine ekle
    print("🔄 İlk kontrol yapılıyor...")
    tokens = fetch_tokens()
    for token in tokens:
        token_id = token.get('id')
        if token_id:
            seen_token_ids.add(token_id)
    print(f"✅ {len(seen_token_ids)} token görülenler listesine eklendi")
    
    # Başlangıç mesajı
    try:
        await bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text=f"🤖 <b>Token Tracker Başlatıldı!</b>\n\n"
                 f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                 f"🔄 Kontrol aralığı: {CHECK_INTERVAL} saniye",
            parse_mode='HTML'
        )
    except Exception as e:
        print(f"⚠️ Başlangıç mesajı gönderilemedi: {e}")
    
    # Sürekli kontrol döngüsü
    print(f"🔄 Her {CHECK_INTERVAL} saniyede bir kontrol başlatılıyor...")
    while True:
        try:
            await check_new_tokens(bot)
        except KeyboardInterrupt:
            print("\n⏹️ Bot durduruldu")
            break
        except Exception as e:
            print(f"❌ Hata: {e}")
        
        await asyncio.sleep(CHECK_INTERVAL)

if __name__ == '__main__':
    asyncio.run(main())