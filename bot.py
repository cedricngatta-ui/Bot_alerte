import os
import schedule
import time
import asyncio
import threading
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

from scraper import get_prix
from historique import sauvegarder_prix
from alerter import envoyer_alerte

load_dotenv()
TOKEN = os.getenv("TOKEN")

produits_surveilles = []

NOM, URL, PRIX = range(3)

# ─── UTILITAIRES ─────────────────────────────────────

def formater_prix(prix):
    return f"{int(prix):,}".replace(",", " ")

# ─── MENU PRINCIPAL ──────────────────────────────────

def menu_principal():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔍 Surveiller un produit", callback_data="surveille")],
        [InlineKeyboardButton("📦 Mes produits",          callback_data="liste")],
        [InlineKeyboardButton("✏️ Modifier un prix",      callback_data="modifierprix")],
        [InlineKeyboardButton("🔴 Tout arrêter",          callback_data="stop")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Bienvenue sur *AlertePrix* !\n\n"
        "Je vous aide à surveiller les prix "
        "de vos produits préférés.\n\n"
        "Choisissez une option ci-dessous "
        "pour commencer.",
        parse_mode="Markdown",
        reply_markup=menu_principal()
    )

async def bouton_clique(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "liste":
        if not produits_surveilles:
            await query.message.reply_text(
                "Aucun produit surveillé pour l'instant.",
                reply_markup=menu_principal()
            )
        else:
            texte = "📦 *Mes produits surveillés :*\n\n"
            for p in produits_surveilles:
                texte += (
                    f"• *{p['nom']}*\n"
                    f"  └ Cible : {formater_prix(p['prix_cible'])} FCFA\n\n"
                )
            await query.message.reply_text(
                texte,
                parse_mode="Markdown",
                reply_markup=menu_principal()
            )

    elif query.data == "stop":
        produits_surveilles.clear()
        await query.message.reply_text(
            "🛑 Surveillance arrêtée.\n"
            "Tous vos produits ont été retirés.",
            reply_markup=menu_principal()
        )

    elif query.data == "menu":
        await query.message.reply_text(
            "Choisissez une option ci-dessous pour commencer.",
            reply_markup=menu_principal()
        )

# ─── CONVERSATION /surveille ─────────────────────────

async def surveille_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.message.reply_text(
            "🛍️ Quel est le nom du produit "
            "que vous souhaitez surveiller ?"
        )
    else:
        await update.message.reply_text(
            "🛍️ Quel est le nom du produit "
            "que vous souhaitez surveiller ?"
        )
    return NOM

async def recevoir_nom(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["nom"] = update.message.text.strip()
    await update.message.reply_text(
        "🔗 Merci ! Envoyez-moi le lien (URL) du produit."
    )
    return URL

async def recevoir_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["url"] = update.message.text.strip()
    await update.message.reply_text(
        "💰 À quel prix souhaitez-vous être alerté ? (en FCFA)"
    )
    return PRIX

async def recevoir_prix(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        prix_cible = float(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Prix invalide. Entre un nombre ex: 15000")
        return PRIX

    nom = context.user_data["nom"]
    url = context.user_data["url"]
    chat_id = update.message.chat_id

    await update.message.reply_text("🔍 Je vérifie le prix sur la page, patientez...")

    prix_actuel = get_prix(url)

    if prix_actuel is None:
        await update.message.reply_text(
            "❌ Impossible de lire le prix sur cette page.\n"
            "Vérifiez que l'URL est correcte.",
            reply_markup=menu_principal()
        )
        return ConversationHandler.END

    produits_surveilles.append({
        "nom": nom,
        "url": url,
        "prix_cible": prix_cible,
        "chat_id": chat_id
    })

    sauvegarder_prix(nom, url, prix_cible, prix_actuel)

    await update.message.reply_text(
        f"✅ Alerte activée avec succès !\n"
        f"Je vous notifierai dès que le prix "
        f"de *{nom}* sera inférieur ou égal "
        f"à *{formater_prix(prix_cible)} FCFA*.",
        parse_mode="Markdown",
        reply_markup=menu_principal()
    )
    return ConversationHandler.END

async def annuler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❌ Action annulée.",
        reply_markup=menu_principal()
    )
    return ConversationHandler.END

# ─── CONVERSATION /modifierprix ──────────────────────

async def modifierprix_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not produits_surveilles:
        if update.callback_query:
            await update.callback_query.message.reply_text(
                "Aucun produit surveillé pour l'instant.",
                reply_markup=menu_principal()
            )
        else:
            await update.message.reply_text(
                "Aucun produit surveillé pour l'instant.",
                reply_markup=menu_principal()
            )
        return ConversationHandler.END

    texte = "✏️ Quel produit souhaitez-vous modifier ?\n\n"
    for p in produits_surveilles:
        texte += f"• {p['nom']} — {formater_prix(p['prix_cible'])} FCFA\n"

    if update.callback_query:
        await update.callback_query.message.reply_text(texte)
    else:
        await update.message.reply_text(texte)
    return NOM

async def modifierprix_nom(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nom = update.message.text.strip()
    produit_trouve = None
    for p in produits_surveilles:
        if p["nom"].lower() == nom.lower():
            produit_trouve = p
            break

    if produit_trouve is None:
        await update.message.reply_text(
            f"❌ Produit *{nom}* introuvable.",
            parse_mode="Markdown",
            reply_markup=menu_principal()
        )
        return ConversationHandler.END

    context.user_data["produit_a_modifier"] = produit_trouve
    await update.message.reply_text(
        f"💰 Nouveau prix cible pour *{nom}* ? (en FCFA)\n"
        f"Prix actuel : *{formater_prix(produit_trouve['prix_cible'])} FCFA*",
        parse_mode="Markdown"
    )
    return PRIX

async def modifierprix_prix(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nouveau_prix = float(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Prix invalide. Entre un nombre ex: 70000")
        return PRIX

    produit = context.user_data["produit_a_modifier"]
    ancien_prix = produit["prix_cible"]
    produit["prix_cible"] = nouveau_prix

    await update.message.reply_text(
        f"✅ Prix mis à jour pour *{produit['nom']}*\n\n"
        f"Ancien prix : *{formater_prix(ancien_prix)} FCFA*\n"
        f"Nouveau prix : *{formater_prix(nouveau_prix)} FCFA*",
        parse_mode="Markdown",
        reply_markup=menu_principal()
    )
    return ConversationHandler.END

# ─── COMMANDES DIRECTES ──────────────────────────────

async def liste(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not produits_surveilles:
        await update.message.reply_text(
            "Aucun produit surveillé pour l'instant.",
            reply_markup=menu_principal()
        )
        return

    texte = "📦 *Mes produits surveillés :*\n\n"
    for p in produits_surveilles:
        texte += (
            f"• *{p['nom']}*\n"
            f"  └ Cible : {formater_prix(p['prix_cible'])} FCFA\n\n"
        )
    await update.message.reply_text(
        texte,
        parse_mode="Markdown",
        reply_markup=menu_principal()
    )

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    produits_surveilles.clear()
    await update.message.reply_text(
        "🛑 Surveillance arrêtée.\n"
        "Tous vos produits ont été retirés.",
        reply_markup=menu_principal()
    )

async def tester_alerte(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔍 Vérification en cours...")
    await verifier_tous_les_prix()
    await update.message.reply_text(
        "✅ Vérification terminée.",
        reply_markup=menu_principal()
    )

# ─── VÉRIFICATION AUTOMATIQUE ────────────────────────

async def verifier_tous_les_prix():
    for produit in produits_surveilles:
        prix_actuel = get_prix(produit["url"])
        if prix_actuel is None:
            continue
        sauvegarder_prix(produit["nom"], produit["url"], produit["prix_cible"], prix_actuel)
        if prix_actuel <= produit["prix_cible"]:
            await envoyer_alerte(
                produit["chat_id"],
                produit["nom"],
                prix_actuel,
                produit["prix_cible"],
                produit["url"]
            )

def lancer_verification():
    asyncio.run(verifier_tous_les_prix())

# ─── LANCEMENT ───────────────────────────────────────

if __name__ == "__main__":
    schedule.every(1).hours.do(lancer_verification)

    app = ApplicationBuilder().token(TOKEN).build()

    conv_surveille = ConversationHandler(
        entry_points=[
            CommandHandler("surveille", surveille_start),
            CallbackQueryHandler(surveille_start, pattern="^surveille$")
        ],
        states={
            NOM:  [MessageHandler(filters.TEXT & ~filters.COMMAND, recevoir_nom)],
            URL:  [MessageHandler(filters.TEXT & ~filters.COMMAND, recevoir_url)],
            PRIX: [MessageHandler(filters.TEXT & ~filters.COMMAND, recevoir_prix)],
        },
        fallbacks=[CommandHandler("annuler", annuler)]
    )

    conv_modifier = ConversationHandler(
        entry_points=[
            CommandHandler("modifierprix", modifierprix_start),
            CallbackQueryHandler(modifierprix_start, pattern="^modifierprix$")
        ],
        states={
            NOM:  [MessageHandler(filters.TEXT & ~filters.COMMAND, modifierprix_nom)],
            PRIX: [MessageHandler(filters.TEXT & ~filters.COMMAND, modifierprix_prix)],
        },
        fallbacks=[CommandHandler("annuler", annuler)]
    )

    app.add_handler(conv_surveille)
    app.add_handler(conv_modifier)
    app.add_handler(CallbackQueryHandler(bouton_clique))
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("liste", liste))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("verifier", tester_alerte))

    print("✅ Bot démarré. En attente de commandes...")

    thread = threading.Thread(
        target=lambda: [schedule.run_pending() or time.sleep(60) for _ in iter(int, 1)],
        daemon=True
    )
    thread.start()

    app.run_polling(drop_pending_updates=True)