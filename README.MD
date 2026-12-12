# Wi-Fi Radar & Key Studio

Application graphique Python (`tkinter`) conçue pour Windows afin d'auditer les réseaux Wi-Fi à proximité, consulter les profils enregistrés via `netsh wlan`, filtrer les SSID en temps réel, copier les mots de passe dans le presse-papiers et surveiller les réseaux en mode `Watch auto`.

---

## Fonctionnalités de l'application

* **Nom de l'appareil dans l'en-tête :** détecte automatiquement le nom du PC (`platform.node()`) pour l'afficher dans la barre supérieure et la barre d'état.
* **Interface sombre lisible :** design `tkinter` / `ttk` sombre avec des couleurs simples et contrastées.
* **Radar & onde en direct (`Canvas`) :** animation continue du radar et de l'onde de signal sans bloquer l'interface.
* **Apparition animée des résultats :** affichage progressif des réseaux détectés à chaque balayage.
* **Filtrage instantané :** recherche par mot-clé dans le SSID en temps réel.
* **Copie rapide du code Wi-Fi :** bouton dédié ou double-clic sur une ligne pour copier le mot de passe enregistré via `clip`.
* **Masquage des mots de passe :** option pour masquer ou afficher les clés enregistrées.
* **Mode `Watch auto` :** relance automatiquement les scans à intervalles réguliers sans fermer la fenêtre.

---

## Versions & Prérequis (`Python` et `pip`)

* **Python :** version **3.10 ou supérieure** recommandée (les versions récentes incluent `3.14.11` et `3.15.3`). `tkinter`, `ctypes`, `threading` et `subprocess` sont inclus dans la bibliothèque standard de Python sur Windows.
* **pip :** gestionnaire de paquets Python (version récente **26.3.1**, requérant Python 3.10+).

### 1. Vérifier Python et `pip`

```cmd
python --version
python -m pip --version
