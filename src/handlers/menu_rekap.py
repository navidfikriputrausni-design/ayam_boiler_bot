import json
from telebot import types
from config import DATA_FILE


def load_data():
    """Membaca data kandang dari file JSON."""
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def register_handlers(bot):
    @bot.message_handler(commands=["start", "menu"])
    def send_welcome(message):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_stok = types.KeyboardButton("/stok")
        btn_rekap = types.KeyboardButton("/rekap")
        markup.add(btn_stok, btn_rekap)

        teks = (
            "🐔 *Selamat datang di Bot Kandang Ayam Broiler*\n\n"
            "Pilih menu yang tersedia:\n"
            "• /stok — Cek sisa populasi ayam saat ini\n"
            "• /rekap — Lihat ringkasan laporan kandang"
        )
        bot.reply_to(message, teks, parse_mode="Markdown", reply_markup=markup)

    @bot.message_handler(commands=["stok"])
    def cek_stok(message):
        try:
            data = load_data()
            kapasitas = data.get("kapasitas_awal", 0)
            sisa = data.get("sisa_populasi", 0)
            total_mati = sum(item.get("jumlah", 0) for item in data.get("kematian", []))

            teks = (
                "📊 *Status Populasi Kandang*\n\n"
                f"• Kapasitas Awal: {kapasitas:,} ekor\n"
                f"• Total Kematian: {total_mati:,} ekor\n"
                f"• Sisa Populasi: *{sisa:,} ekor*"
            )
            bot.reply_to(message, teks, parse_mode="Markdown")
        except Exception as e:
            bot.reply_to(message, f"Gagal membaca data stok: {e}")

    @bot.message_handler(commands=["rekap"])
    def cek_rekap(message):
        try:
            data = load_data()
            sisa = data.get("sisa_populasi", 0)
            jml_kematian = len(data.get("kematian", []))
            jml_kesehatan = len(data.get("kesehatan", []))
            jml_pakan = len(data.get("pakan", []))
            jml_insiden = len(data.get("insiden_darurat", []))
            jml_penjarangan = len(data.get("penjarangan", []))
            jml_panen = len(data.get("panen", []))

            teks = (
                "📋 *Rekap Laporan Kandang*\n\n"
                f"• Sisa Populasi: *{sisa:,} ekor*\n"
                f"• Laporan Kematian: {jml_kematian} catatan\n"
                f"• Laporan Kesehatan: {jml_kesehatan} catatan\n"
                f"• Laporan Pakan: {jml_pakan} catatan\n"
                f"• Insiden Darurat: {jml_insiden} catatan\n"
                f"• Penjarangan: {jml_penjarangan} catatan\n"
                f"• Panen: {jml_panen} catatan"
            )
            bot.reply_to(message, teks, parse_mode="Markdown")
        except Exception as e:
            bot.reply_to(message, f"Gagal membaca data rekap: {e}")