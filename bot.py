import os
import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.environ["BOT_TOKEN"]
URL = "https://ТВОЙ-САЙТ-КОЛЛЕДЖА/raspisanie"
GROUP = "ТВОЯ ГРУППА"


def get_schedule():
    response = requests.get(URL, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    result = []
    for table in soup.find_all("table"):
        for row in table.find_all("tr"):
            cells = [cell.get_text(" ", strip=True) for cell in row.find_all(["td", "th"])]
            if any(GROUP in cell for cell in cells):
                result.append(" | ".join(cells))

    return "\n".join(result) or "Расписание для группы не найдено."


async def start(update: Update, context):
    await update.message.reply_text(
        "Привет! Нажми /today, чтобы получить актуальное расписание."
    )


async def today(update: Update, context):
    try:
        text = get_schedule()
    except Exception:
        text = "Не удалось открыть сайт колледжа. Попробуй позже."
    await update.message.reply_text(text[:4000])


def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("today", today))
    app.run_polling()


if __name__ == "__main__":
    main()
