import os, asyncio, logging, datetime
from zoneinfo import ZoneInfo
import requests
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (Application, CommandHandler, MessageHandler,
                          filters, ContextTypes)

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("weatherbot")

TOKEN = os.environ["BOT_TOKEN"]
ALLOWED = {int(x) for x in os.environ["ALLOWED_CHAT_IDS"].split(",") if x.strip()}
CITY = os.getenv("CITY", "Baki")
LAT = os.getenv("LAT", "40.4093")
LON = os.getenv("LON", "49.8671")
TZ = os.getenv("TZ", "Asia/Baku")
SEND_HOUR = int(os.getenv("SEND_HOUR", "7"))

MENU = ReplyKeyboardMarkup([["🌤 Bu gün", "ℹ️ Kömək"]], resize_keyboard=True)


def get_weather():
    r = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": LAT, "longitude": LON,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto", "forecast_days": 1,
        },
        timeout=10,
    )
    r.raise_for_status()
    d = r.json()["daily"]
    return d["temperature_2m_min"][0], d["temperature_2m_max"][0], d["precipitation_probability_max"][0]


def build_message():
    tmin, tmax, rain = get_weather()
    tips = []
    if rain >= 40:
        tips.append("☂️ Çətir götür!")
    if tmin < 15 or tmax < 20:
        tips.append("🧥 Gödəkçə lazım olacaq.")
    if tmax >= 30:
        tips.append("🕶 Çox istidir, su götür.")
    if not tips:
        tips.append("👍 Rahat geyin, xüsusi bir şey lazım deyil.")
    return (f"📍 {CITY}\n🌡 {tmin:.0f}°C … {tmax:.0f}°C\n"
            f"🌧 Yağış ehtimalı: {rain}%\n\n" + "\n".join(tips))


def allowed(update: Update) -> bool:
    return update.effective_chat and update.effective_chat.id in ALLOWED


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return  # icazəsiz şəxsə cavab vermirik
    await update.message.reply_text("Salam! Hər səhər hava məlumatı göndərəcəm.", reply_markup=MENU)


async def today(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return
    try:
        msg = await asyncio.to_thread(build_message)
    except Exception:
        log.exception("Hava alınmadı")
        msg = "Hava məlumatını hazırda ala bilmədim, bir az sonra yenə yoxla."
    await update.message.reply_text(msg, reply_markup=MENU)


async def morning_job(ctx: ContextTypes.DEFAULT_TYPE):
    try:
        msg = await asyncio.to_thread(build_message)
    except Exception:
        log.exception("Səhər mesajı alınmadı")
        return
    for chat_id in ALLOWED:
        try:
            await ctx.bot.send_message(chat_id, msg)
        except Exception:
            log.exception("Göndərmə xətası %s", chat_id)


async def on_error(update, ctx: ContextTypes.DEFAULT_TYPE):
    log.error("Xəta baş verdi", exc_info=ctx.error)  # bot düşmür


def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler(["start", "help"], start))
    app.add_handler(CommandHandler("weather", today))
    app.add_handler(MessageHandler(filters.Regex("Bu gün"), today))
    app.add_handler(MessageHandler(filters.Regex("Kömək"), start))
    app.add_error_handler(on_error)
    app.job_queue.run_daily(
        morning_job, time=datetime.time(SEND_HOUR, 0, tzinfo=ZoneInfo(TZ))
    )
    app.run_polling()


if __name__ == "__main__":
    main()
