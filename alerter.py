import os
from dotenv import load_dotenv
from telegram import Bot

load_dotenv()
TOKEN = os.getenv("TOKEN")

def formater_prix(prix):
    return f"{int(prix):,}".replace(",", " ")

async def envoyer_alerte(chat_id, nom, prix_actuel, prix_cible, url):
    bot = Bot(token=TOKEN)
    message = (
        f"🎉 Bonne nouvelle ! Le prix de "
        f"*{nom}* est passé à "
        f"*{formater_prix(prix_actuel)} FCFA* 🔥\n\n"
        f"Voir le produit 👉 {url}"
    )
    await bot.send_message(
        chat_id=chat_id,
        text=message,
        parse_mode="Markdown"
    )