# Chapitre 5 : Analyse des besoins et spécifications fonctionnelles

## 5.1. Cartographie des processus actuels
Le processus actuel commence par un appel client ou l'envoi d'un email. La demande est notée manuellement dans un tableur Excel. L'agent cherche ensuite la solution ou escalade au service technique. Le client est informé par rappel téléphonique. Ce flux souffre de ruptures de communication et d'une perte d'information lors des passages de relais.

## 5.2. Persona et parcours utilisateur
Nous avons identifié deux personas principaux :
-   **Jean, Client Particulier :** Il a acheté un équipement défectueux. Il veut une solution rapide sans avoir à patienter au téléphone. Son parcours idéal passe par un chatbot qui lui permet d'ouvrir un ticket et de suivre son avancement en ligne.
-   **Awa, Agent SAV :** Elle gère des dizaines de dossiers simultanément. Elle a besoin d'un tableau de bord centralisant les demandes urgentes et d'outils d'automatisation pour les réponses types.

## 5.3. Diagrammes de cas d’utilisation
Les principaux cas d'utilisation incluent :
-   Soumettre une demande d'assistance (Client).
-   Suivre le statut d'un ticket (Client).
-   Consulter la base de connaissances (Client/Agent).
-   Qualifier et assigner un ticket (Système/Agent).
-   Générer des rapports de performance (Manager).

## 5.4. Exigences fonctionnelles et non fonctionnelles
### Exigences fonctionnelles :
-   Formulaire de contact intelligent (qualification automatique).
-   Moteur de workflow pour l'assignation automatique.
-   Interface de gestion des tickets pour les agents.
-   Notifications automatiques (Email/SMS).

### Exigences non fonctionnelles :
-   **Disponibilité :** 99.9%.
-   **Sécurité :** Chiffrement des données personnelles et authentification forte.
-   **Scalabilité :** Capacité à traiter jusqu'à 1000 tickets par jour sans dégradation de performance.
