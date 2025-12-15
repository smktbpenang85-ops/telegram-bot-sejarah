import os
import asyncio
from typing import Dict, Any

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ContextTypes, filters
)

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()

# =========================
# DATA SOALAN: BAB 1 (A/B)
# =========================
BAB1 = [
    {
        "q": "Soalan 1: Undang-Undang Laut Melaka berkaitan dengan peraturan pelayaran di laut.\nA. Betul\nB. Salah",
        "ans": "A",
        "exp": "Undang-Undang Laut Melaka mengawal tugas nakhoda, anak kapal dan perdagangan laut."
    },
    {
        "q": "Soalan 2: Undang-Undang Laut Melaka digunakan untuk menguruskan kes di darat.\nA. Betul\nB. Salah",
        "ans": "B",
        "exp": "Urusan di darat dikawal oleh Hukum Kanun Melaka, bukan undang-undang laut."
    },
    {
        "q": "Soalan 3: Pembesar membantu sultan dalam pentadbiran kerajaan.\nA. Betul\nB. Salah",
        "ans": "A",
        "exp": "Pembesar seperti Bendahara dan Temenggung menjalankan tugas pentadbiran."
    },
    {
        "q": "Soalan 4: Rakyat hanya berperanan sebagai pemerintah dalam Kesultanan Melayu Melaka.\nA. Betul\nB. Salah",
        "ans": "B",
        "exp": "Rakyat menyokong kerajaan melalui ketaatan dan pekerjaan."
    },
    {
        "q": "Soalan 5: Kesultanan Melayu Melaka mempunyai sistem undang-undang yang tersusun.\nA. Betul\nB. Salah",
        "ans": "A",
        "exp": "KMM mempunyai Hukum Kanun Melaka dan Undang-Undang Laut Melaka."
    },
    {
        "q": "Soalan 6: Kesultanan Melayu Melaka tidak mempunyai wilayah pengaruh.\nA. Betul\nB. Salah",
        "ans": "B",
        "exp": "Wilayah pengaruh menunjukkan kekuasaan dan kedaulatan KMM."
    },
    {
        "q": "Soalan 7: Sultan merupakan pemerintah tertinggi dalam Kesultanan Melayu Melaka.\nA. Betul\nB. Salah",
        "ans": "A",
        "exp": "Sultan mempunyai kuasa tertinggi dalam pemerintahan dan pentadbiran."
    },
    {
        "q": "Soalan 8: Bendahara ialah pembesar tertinggi selepas sultan.\nA. Betul\nB. Salah",
        "ans": "A",
        "exp": "Bendahara ialah penasihat utama dan ketua pentadbiran."
    },
    {
        "q": "Soalan 9: Temenggung bertanggungjawab menjaga keselamatan dan keamanan.\nA. Betul\nB. Salah",
        "ans": "A",
        "exp": "Temenggung menjaga keamanan, undang-undang dan urusan penjara."
    },
    {
        "q": "Soalan 10: Pembesar Empat Lipatan tidak mempunyai tugas khusus.\nA. Betul\nB. Salah",
        "ans": "B",
        "exp": "Setiap pembesar ada peranan/tugas khusus dalam pentadbiran."
    },
]

# =========================
# STATE RINGKAS PER USER
# =========================
# user_state[user_id] = {"mode":"BAB1", "idx":0, "score":0}
user_state: Dict[int, Dict[str, Any]] = {}

KB = ReplyKeyboardMarkup([["A", "B"], ["/bab1", "/ulang", "/henti"]], resize_keyboard=True)

def get_uid(update: Update) -> int:
    return update.effective_user.id

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Bot Layak Sijil Sejarah SPM\n"
        "Arahan:\n"
        "✅ /bab1  = mula latihan Bab 1 (A/B)\n"
        "🔁 /ulang = ulang soalan semasa\n"
        "⛔ /henti = berhenti\n\n"
        "Tekan /bab1 untuk mula.",
        reply_markup=KB
    )

async def bab1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = get_uid(update)
    user_state[uid] = {"mode": "BAB1", "idx": 0, "score": 0}
    await update.message.reply_text("📘 Latihan Bab 1 bermula!", reply_markup=KB)
    await send_question(update, uid)

async def ulang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = get_uid(update)
    if uid not in user_state:
        await update.message.reply_text("Tiada sesi aktif. Taip /bab1 untuk mula.", reply_markup=KB)
        return
    await send_question(update, uid)

async def henti(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = get_uid(update)
    st = user_state.pop(uid, None)
    if not st:
        await update.message.reply_text("Tiada sesi aktif.", reply_markup=KB)
        return
    await update.message.reply_text(
        f"Sesi dihentikan. Skor akhir: {st.get('score',0)}/10\n"
        "Taip /bab1 untuk mula semula.",
        reply_markup=KB
    )

async def send_question(update: Update, uid: int):
    st = user_state.get(uid)
    if not st or st["mode"] != "BAB1":
        await update.message.reply_text("Taip /bab1 untuk mula.", reply_markup=KB)
        return

    idx = st["idx"]
    if idx >= len(BAB1):
        await update.message.reply_text(
            f"✅ Tamat Bab 1!\nSkor: {st['score']}/{len(BAB1)}\n"
            "Taip /bab1 untuk ulang semula.",
            reply_markup=KB
        )
        user_state.pop(uid, None)
        return

    await update.message.reply_text(BAB1[idx]["q"], reply_markup=KB)

async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = get_uid(update)
    text = (update.message.text or "").strip().upper()

    if uid not in user_state:
        await update.message.reply_text("Taip /bab1 untuk mula latihan.", reply_markup=KB)
        return

    st = user_state[uid]
    if st["mode"] != "BAB1":
        await update.message.reply_text("Taip /bab1 untuk mula.", reply_markup=KB)
        return

    if text not in ["A", "B"]:
        await update.message.reply_text("Jawab dengan A atau B sahaja.", reply_markup=KB)
        return

    idx = st["idx"]
    item = BAB1[idx]
    correct = item["ans"]

    if text == correct:
        st["score"] += 1
        await update.message.reply_text(f"✅ BETUL\n📝 {item['exp']}", reply_markup=KB)
    else:
        await update.message.reply_text(f"❌ SALAH\n✅ Jawapan: {correct}\n📝 {item['exp']}", reply_markup=KB)

    st["idx"] += 1
    await send_question(update, uid)

def main():
    if not TOKEN:
        raise RuntimeError("Sila set TELEGRAM_BOT_TOKEN dahulu.")

    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.set_event_loop(asyncio.new_event_loop())

    app = Application.builder().token(TOKEN).build()
    

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("mula", start))
    app.add_handler(CommandHandler("bab1", bab1))
    app.add_handler(CommandHandler("ulang", ulang))
    app.add_handler(CommandHandler("henti", henti))

    # Jawapan A/B
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_answer))

    app.run_polling()

if __name__ == "__main__":
    main()
