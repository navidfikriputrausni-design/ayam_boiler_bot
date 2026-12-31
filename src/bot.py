import telebot
from config import TELEGRAM_TOKEN
from handlers import menu_rekap

if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_TOKEN belum diisi di file .env!")

bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Daftarkan semua handler fitur
menu_rekap.register_handlers(bot)

if __name__ == "__main__":
    print("Bot Kandang Ayam Broiler sedang berjalan... Tekan Ctrl+C untuk berhenti.")
    bot.infinity_polling()