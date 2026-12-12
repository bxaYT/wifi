# Wi-Fi Radar & Key Studio — Configuration & Environnement PC

Application graphique Python (`tkinter`) conçue pour Windows afin d'auditer les réseaux Wi-Fi à proximité, consulter les profils enregistrés via `netsh wlan`, filtrer les SSID en temps réel, copier les mots de passe dans le presse-papiers et surveiller les réseaux en mode `Watch auto`.

---

## Configuration Matérielle (PC Principal)

* **Nom de l'appareil :** détecté dynamiquement au lancement via `platform.node()`
* **Processeur (CPU) :** AMD Ryzen 5 PRO 4650U avec Radeon Graphics intégrée
* **Stockage :** SSD de 1 To (débits d'environ 2 à 3 Go/s)
* **Système d'exploitation :** Windows 11
* **Périphériques audio :**
  * Casque Bluetooth Hoco W45
  * Écouteurs sans fil Hoco EQ2

---

## Système, Outils & Environnement de Travail

* **Langages & Frameworks :** Python, HTML, CSS, JavaScript, TypeScript, Tailwind CSS, React, Node.js, Express, PostgreSQL
* **Éditeur & Collaboration :** Visual Studio Code (extensions SSH et Live Share)
* **Conteneurisation & Réseau local :** Docker Desktop 29.1.5, Cloudflare Tunnel, playit.gg, ngrok
* **Serveur domestique dédié :** Ubuntu Server avec CasaOS pour le stockage et les transferts de fichiers en réseau local
* **Navigateur web :** Brave
* **Autres OS testés / explorés :** AtlasOS, ReviOS, Zorin OS

---

## Fonctionnalités de l'Interface Graphique (`wifi_scanner_gui.py`)

* **Thème sombre lisible :** interface `tkinter` / `ttk` sombre avec des couleurs simples et contrastées.
* **Radar & onde en direct (`Canvas`) :** animation continue du radar et de l'onde de signal sans bloquer l'interface.
* **Apparition animée des résultats :** affichage progressif des réseaux détectés à chaque balayage.
* **Filtrage instantané :** recherche par mot-clé dans le SSID en temps réel.
* **Copie rapide du code Wi-Fi :** bouton dédié ou double-clic sur une ligne pour copier le mot de passe enregistré via `clip`.
* **Masquage des mots de passe :** option pour masquer ou afficher les clés enregistrées.
* **Mode `Watch auto` :** relance automatiquement les scans à intervalles réguliers sans fermer la fenêtre.

---

## Installation & Démarrage

1. Vérifier que **Python 3** est installé sur Windows :
   ```cmd
   python --version