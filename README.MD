# Wi-Fi Radar (`wifi_scanner.py`)

Utilitaire en ligne de commande (CLI) en Python pour Windows permettant d'auditer les réseaux Wi-Fi à proximité, lire les mots de passe des profils enregistrés via `netsh wlan`, filtrer les SSID, surveiller en continu (`--watch`) et copier un code Wi-Fi sans interrompre la boucle.

---

## Fonctionnalités de `wifi_scanner.py`

* **Nom de l'appareil dans l'en-tête :** affiche dynamiquement le nom du PC (`platform.node()`).
* **Radar & ondes en direct :** animations radar, barres de signal et tableaux mis à jour via `rich`.
* **Copie sans couper `--watch` :** pendant l'attente entre deux scans en mode `--watch`, appuie sur **`c`** dans CMD pour choisir un réseau (`#` ou SSID) et copier son mot de passe, puis la boucle reprend.
* **Copie directe ou interactive :** options `-c` / `--copy` ou `--pick` pour copier le mot de passe d'un réseau.
* **Filtrage & masquage :** filtre par mot-clé (`-f` / `--filter`), `--saved-only`, `--nearby-only` et masquage des clés (`--mask-pass`).
* **Contrôle de fermeture :** pause en fin d'exécution par défaut pour éviter la fermeture brusque de la fenêtre, désactivable avec `--no-pause`.

---

## Versions & Prérequis (`Python` et `pip`)

* **Python :** version **3.10 ou supérieure** recommandée (`3.14.11` / `3.15.3`). `ctypes`, `subprocess`, `msvcrt` et `argparse` font partie de la bibliothèque standard Windows.
* **pip :** gestionnaire de paquets Python (version récente **26.3.1**, requérant Python 3.10+).
* **Dépendance optionnelle (`rich`) :** nécessaire pour les tableaux, barres de progression et animations en terminal.

### 1. Vérifier Python et `pip`

```cmd
python --version
python -m pip --version
