# Challenge Triple A

Dashboard web léger qui affiche en direct les statistiques d'une machine Linux. Le serveur lit les mesures avec `psutil`, puis les transmet à la page HTML toutes les deux secondes.

## Prérequis de la machine virtuelle

- Ubuntu Desktop 22.04 LTS ou plus récent
- Au moins 2 Go de mémoire vive et 15 Go de stockage
- Réseau activé dans le logiciel de virtualisation
- Un utilisateur Ubuntu avec les droits `sudo`

Dans l'assistant de création de votre logiciel de virtualisation, créez une machine Linux 64 bits, attribuez-lui ces ressources, attachez l'image ISO officielle Ubuntu Desktop, puis démarrez-la et suivez l'installation graphique. Créez votre utilisateur administrateur quand l'assistant le demande. Après le premier démarrage, ouvrez un terminal.

## Installation et lancement

Dans Ubuntu, placez le dossier `triple-a-monitor` dans votre dossier personnel, ouvrez un terminal dans ce dossier, puis lancez :

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python monitor.py
```

Laissez le terminal ouvert, puis ouvrez Firefox dans la VM à l'adresse <http://127.0.0.1:5000>.

## Choisir le dossier analysé

Par défaut, le script analyse `~/Documents`. Il compte les fichiers `.txt`, `.py`, `.pdf` et `.jpg` dans ce dossier et ses sous-dossiers visibles. Les pourcentages sont calculés sur le total de ces quatre types. Pour choisir un autre dossier :

```bash
FILE_SCAN_PATH="$HOME" python monitor.py
```

Adaptez le chemin, par exemple `FILE_SCAN_PATH="$HOME/Documents" python monitor.py`. Les dossiers cachés sont ignorés et les répertoires illisibles sont sautés. Un dossier très volumineux peut ralentir l'actualisation, car le comptage est recalculé à chaque rafraîchissement.

## Lecture des mesures

- Les cœurs indiqués sont les cœurs logiques.
- La fréquence peut être indisponible sur certains environnements virtualisés.
- Le classement des trois processus additionne leurs pourcentages CPU et RAM. Les listes complètes par CPU et par RAM sont aussi présentes dans `/api/stats`.
- La mémoire est exprimée en Go (base 1024).
- Pour consulter les données JSON : <http://127.0.0.1:5000/api/stats>.

## Fichiers

- `monitor.py` : collecte des données et serveur web
- `templates/template.html` : page HTML5 et variables de rendu
- `static/template.css` : mise en forme responsive
- `requirements.txt` : dépendances Python
