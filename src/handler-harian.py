from datetime import datetime
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from storage_stub import DISEASE_OPTIONS, record_disease, record_feed, record_mortality
from validators import normalize_disease, parse_positive_int

# State ConversationHandler
SAKIT_UMUR, SAKIT_OBAT = range(2)
PAKAN_UMUR, PAKAN_JENIS, PAKAN_SAK = range(10, 13)


# --- F-02: /mati <jumlah> [alasan] ---
async def mati_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    if not context.args:
        await update.message.reply_text("Format: /mati <jumlah> [alasan]\nContoh: /mati 15 cekrek")
        return

    jumlah = parse_positive_int(context.args[0])
    if jumlah is None:
        await update.message.reply_text("Jumlah kematian harus berupa angka bulat lebih dari 0.")
        return

    alasan = " ".join(context.args[1:]).strip() or "tidak disebutkan"
    alasan_kanonis = normalize_disease(alasan) or alasan

    res = record_mortality(jumlah=jumlah, alasan=alasan_kanonis)
    tanggal_tampil = datetime.now().strftime("%d-%m-%Y")

    lines = [
        "[OK] Data kematian tercatat!",
        f"Tanggal       : {tanggal_tampil}",
        f"Jumlah Mati   : {res['jumlah']} ekor",
        f"Alasan        : {res['alasan']}",
        f"Sisa Populasi : {res['sisa_populasi']} ekor",
        f"Rasio Kematian: {res['rasio_persen']}% dari populasi aktif",
    ]
    if res["alert_pt"]:
        lines.append(
            "\n[!] PERINGATAN: Kematian harian melebihi ambang (>10 ekor). "
            "Notifikasi otomatis telah dikirim ke Admin Kantor PT."
        )
        # TODO (Orang 3 / integrasi): kirim broadcast instan ke ADMIN_PT_CHAT_ID

    await update.message.reply_text("\n".join(lines))


# --- F-03: /sakit (inline keyboard -> umur -> obat) ---
async def sakit_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message:
        return ConversationHandler.END

    keyboard = [
        [
            InlineKeyboardButton("Gumboro", callback_data="sakit:Gumboro"),
            InlineKeyboardButton("Cekrek", callback_data="sakit:Cekrek"),
            InlineKeyboardButton("Kepala Bengkak", callback_data="sakit:Kepala Bengkak"),
        ]
    ]
    await update.message.reply_text(
        "Pilih jenis penyakit yang terdeteksi:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )
    return SAKIT_UMUR


async def sakit_pilih_penyakit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await query.answer()

    penyakit = query.data.split(":", 1)[1] if query.data else ""
    if penyakit not in DISEASE_OPTIONS:
        await query.edit_message_text("Pilihan penyakit tidak valid.")
        return ConversationHandler.END

    context.user_data["sakit_penyakit"] = penyakit
    await query.edit_message_text(f"Penyakit: {penyakit}\nMasukkan umur ayam (hari), misal: 21")
    return SAKIT_UMUR


async def sakit_umur(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message or not update.message.text:
        return SAKIT_UMUR

    umur = parse_positive_int(update.message.text)
    if umur is None:
        await update.message.reply_text("Umur harus angka positif (misal: 21). Coba lagi:")
        return SAKIT_UMUR

    context.user_data["sakit_umur"] = umur
    await update.message.reply_text("Masukkan tindakan / obat yang diberikan (misal: vitamin & isolasi):")
    return SAKIT_OBAT


async def sakit_obat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message or not update.message.text:
        return SAKIT_OBAT

    obat = update.message.text.strip()
    if not obat:
        await update.message.reply_text("Tindakan/obat tidak boleh kosong.")
        return SAKIT_OBAT

    penyakit = context.user_data.get("sakit_penyakit", "Tidak diketahui")
    umur = context.user_data.get("sakit_umur", 0)
    entry = record_disease(penyakit=penyakit, umur_hari=umur, tindakan_obat=obat)
    context.user_data.clear()

    await update.message.reply_text(
        "[OK] Log kesehatan tersimpan!\n"
        f"Tanggal : {entry['tanggal']}\n"
        f"Penyakit: {entry['penyakit']}\n"
        f"Umur    : {entry['umur_hari']} hari\n"
        f"Obat    : {entry['tindakan_obat']}"
    )
    return ConversationHandler.END


# --- F-04: /pakan (umur -> jenis pakan -> jumlah sak) ---
async def pakan_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message:
        return ConversationHandler.END
    await update.message.reply_text("Masukkan umur ayam saat ini (hari), misal: 21:")
    return PAKAN_UMUR


async def pakan_umur(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message or not update.message.text:
        return PAKAN_UMUR

    umur = parse_positive_int(update.message.text)
    if umur is None:
        await update.message.reply_text("Umur harus angka positif (misal: 21). Coba lagi:")
        return PAKAN_UMUR

    context.user_data["pakan_umur"] = umur
    await update.message.reply_text("Masukkan jenis pakan (misal: BR-2):")
    return PAKAN_JENIS


async def pakan_jenis(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message or not update.message.text:
        return PAKAN_JENIS

    jenis = update.message.text.strip()
    if not jenis:
        await update.message.reply_text("Jenis pakan tidak boleh kosong.")
        return PAKAN_JENIS

    context.user_data["pakan_jenis"] = jenis
    await update.message.reply_text("Masukkan jumlah sak pakan (misal: 12):")
    return PAKAN_SAK


async def pakan_sak(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message or not update.message.text:
        return PAKAN_SAK

    sak = parse_positive_int(update.message.text)
    if sak is None:
        await update.message.reply_text("Jumlah sak harus angka bulat positif (misal: 12). Coba lagi:")
        return PAKAN_SAK

    entry = record_feed(
        umur_hari=context.user_data.get("pakan_umur", 0),
        jenis_pakan=context.user_data.get("pakan_jenis", ""),
        jumlah_sak=sak,
    )
    context.user_data.clear()

    await update.message.reply_text(
        "[OK] Pencatatan pakan tersimpan!\n"
        f"Tanggal    : {entry['tanggal']}\n"
        f"Umur       : {entry['umur_hari']} hari\n"
        f"Jenis Pakan: {entry['jenis_pakan']}\n"
        f"Jumlah Sak : {entry['jumlah_sak']}"
    )
    return ConversationHandler.END


async def cancel_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    if update.message:
        await update.message.reply_text("Input dibatalkan.")
    return ConversationHandler.END


def get_harian_handlers() -> list:
    sakit_conv = ConversationHandler(
        entry_points=[CommandHandler("sakit", sakit_start)],
        states={
            SAKIT_UMUR: [
                CallbackQueryHandler(sakit_pilih_penyakit, pattern=r"^sakit:"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, sakit_umur),
            ],
            SAKIT_OBAT: [MessageHandler(filters.TEXT & ~filters.COMMAND, sakit_obat)],
        },
        fallbacks=[CommandHandler("batal", cancel_conversation)],
    )

    pakan_conv = ConversationHandler(
        entry_points=[CommandHandler("pakan", pakan_start)],
        states={
            PAKAN_UMUR: [MessageHandler(filters.TEXT & ~filters.COMMAND, pakan_umur)],
            PAKAN_JENIS: [MessageHandler(filters.TEXT & ~filters.COMMAND, pakan_jenis)],
            PAKAN_SAK: [MessageHandler(filters.TEXT & ~filters.COMMAND, pakan_sak)],
        },
        fallbacks=[CommandHandler("batal", cancel_conversation)],
    )

    return [
        CommandHandler("mati", mati_command),
        sakit_conv,
        pakan_conv,
    ]
