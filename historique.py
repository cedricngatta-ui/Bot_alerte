import csv
import os
from datetime import datetime

FICHIER = "data/produits.csv"

def initialiser_csv():
    # Crée le fichier avec les en-têtes s'il n'existe pas encore
    if not os.path.exists(FICHIER):
        with open(FICHIER, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["nom", "url", "prix_cible", "prix_actuel", "date"])

def sauvegarder_prix(nom, url, prix_cible, prix_actuel):
    initialiser_csv()
    with open(FICHIER, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            nom,
            url,
            prix_cible,
            prix_actuel,
            datetime.now().strftime("%d/%m/%Y %H:%M")
        ])

def lire_produits():
    initialiser_csv()
    produits = []
    with open(FICHIER, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for ligne in reader:
            produits.append(ligne)
    return produits