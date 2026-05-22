import cloudscraper
from bs4 import BeautifulSoup

# cloudscraper simule un vrai navigateur et contourne Cloudflare
scraper = cloudscraper.create_scraper()

def get_prix(url):
    try:
        reponse = scraper.get(url, timeout=15)
        soup = BeautifulSoup(reponse.text, "html.parser")

        # Inspecte toutes les classes contenant un prix
        import re
        matches = re.findall(r'.{0,80}FCFA.{0,80}', reponse.text)
        for m in matches[:5]:
            print(m)  # Pour voir ce que Jumia retourne

        # Sélecteurs connus de Jumia
        selecteurs = [
            ("span", "-b"),
            ("span", "-b -ltr -tal -fs24"),
            ("div",  "-b -ltr -tal -fs24"),
        ]

        for tag, classe in selecteurs:
            bloc = soup.find(tag, class_=classe)
            if bloc:
                texte = bloc.get_text().strip()
                texte = texte.replace("FCFA", "").replace("\xa0", "").replace(" ", "").replace(",", "").strip()
                texte = ''.join(filter(str.isdigit, texte))
                if texte:
                    return float(texte)

        return None

    except Exception as e:
        print(f"Erreur scraping : {e}")
        return None