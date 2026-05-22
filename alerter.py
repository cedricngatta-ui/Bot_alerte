import os
from dotenv import load_dotenv
from telegram import Bot

load_dotenv()

TOKEN = os.getenv("TOKEN")

async def envoyer_alerte(chat_id, nom, prix_actuel, prix_cible):
    bot = Bot(token=TOKEN)
    message = (
        f"🔔 *ALERTE PRIX !*\n\n"
        f"*{nom}*\n"
        f"Prix actuel : *{prix_actuel} FCFA*\n"
        f"Votre cible : *{prix_cible} FCFA*\n\n"
        f"✅ C'est le moment d'acheter !"
    )
    await bot.send_message(
        chat_id=chat_id,
        text=message,
        parse_mode="Markdown"
    )