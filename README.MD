# Wi-Fi Radar & Key Studio

Application graphique Python (`tkinter`) conçue pour Windows afin d'auditer les réseaux Wi-Fi à proximité, consulter les profils enregistrés via `netsh wlan`, filtrer les SSID en temps réel, copier les mots de passe dans le presse-papiers et surveiller les réseaux en mode `Watch auto`.

---

## Fonctionnalités de l'application

* **Nom de l'appareil dans l'en-tête :** récupère automatiquement le nom de la machine (`platform.node()`) pour l'afficher dans la barre supérieure et la barre d'état.
* **Interface sombre lisible :** design `tkinter` / `ttk` sombre avec des couleurs simples et contrastées.
* **Radar & onde en direct (`Canvas`) :** animation continue du radar et de l'onde de signal sans bloquer l'interface.
* **Apparition animée des résultats :** affichage progressif des réseaux détectés à chaque balayage.
* **Filtrage instantané :** recherche par mot-clé dans le SSID en temps réel.
* **Copie rapide du code Wi-Fi :** bouton dédié ou double-clic sur une ligne pour copier le mot de passe enregistré via `clip`.
* **Masquage des mots de passe :** option pour masquer ou afficher les clés enregistrées.
* **Mode `Watch auto` :** relance automatiquement les scans à intervalles réguliers sans fermer la fenêtre.

---

## Prérequis & Démarrage

1. Vérifier que **Python 3** est installé sur Windows :
   ```cmd
   python --version
