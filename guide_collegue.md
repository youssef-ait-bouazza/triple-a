# Challenge Triple A — Guide de mise en place

Bonjour,

Ce dossier contient une application Python qui surveille une machine Linux et affiche les résultats dans un dashboard web.

## 1. Rôle de la machine virtuelle

Le script doit être lancé dans la VM Ubuntu, car il mesure la machine sur laquelle il est exécuté.

La VM doit avoir :

- Ubuntu Desktop 22.04 LTS ou une version plus récente ;
- au minimum 2 Go de RAM ;
- au minimum 15 Go de stockage ;
- une connexion Internet ;
- un utilisateur avec les droits `sudo`.

Si une VM existe déjà, il suffit de vérifier ces éléments. Il n’est pas nécessaire de créer une nouvelle machine.

## 2. Transférer le projet dans Ubuntu

Copier le dossier `triple-a-monitor` dans Ubuntu. Plusieurs méthodes sont possibles :

- dossier partagé VirtualBox ou VMware ;
- transfert du fichier ZIP ;
- clé USB ;
- dépôt Git.

Le dossier doit contenir cette structure :

```text
triple-a-monitor/
├── monitor.py
├── requirements.txt
├── README.md
├── guide_collegue.md
├── templates/
│   └── template.html
└── static/
    └── template.css
```

## 3. Installer l’application dans Ubuntu

Ouvrir un terminal dans le dossier du projet et exécuter les commandes suivantes :

```bash
cd ~/triple-a-monitor
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

La commande `venv` crée un environnement Python isolé. Le fichier `requirements.txt` installe les deux bibliothèques nécessaires :

- `Flask` : serveur web et affichage du dashboard ;
- `psutil` : lecture des informations système.

## 4. Lancer le dashboard

Dans le même terminal :

```bash
source .venv/bin/activate
python monitor.py
```

Laisser ce terminal ouvert. Ouvrir Firefox dans la VM et aller à l’adresse :

```text
http://127.0.0.1:5000
```

Le dashboard se met à jour automatiquement toutes les deux secondes.

Pour arrêter le serveur, revenir dans le terminal et appuyer sur `Ctrl+C`.

## 5. Données collectées

### Processeur

- nombre de cœurs logiques ;
- fréquence actuelle en GHz ;
- pourcentage d’utilisation du CPU.

### Mémoire

- RAM totale en Go ;
- RAM utilisée en Go ;
- pourcentage de RAM utilisé.

### Système

- nom de la machine ;
- distribution Linux et version ;
- heure de démarrage ;
- temps écoulé depuis le démarrage ;
- nombre d’utilisateurs connectés ;
- adresse IP principale.

### Processus

Le script parcourt les programmes en cours d’exécution et relève pour chacun :

- son identifiant ;
- son nom ;
- sa consommation CPU ;
- sa consommation mémoire.

Le dashboard affiche les trois processus les plus gourmands.

### Fichiers

Par défaut, le dossier analysé est :

```text
/home/<utilisateur>/Documents
```

Le script compte uniquement les fichiers portant les extensions suivantes :

```text
.txt, .py, .pdf, .jpg
```

Pour chaque extension, il calcule le nombre de fichiers et le pourcentage par rapport au total.

Pour analyser un autre dossier, lancer par exemple :

```bash
FILE_SCAN_PATH="$HOME" python monitor.py
```

Ou, pour analyser un dossier précis :

```bash
FILE_SCAN_PATH="/home/nom_utilisateur/Documents" python monitor.py
```

## 6. Explication des fichiers

- `monitor.py` collecte les mesures Linux et fournit le serveur web ;
- `templates/template.html` contient la structure HTML5 du dashboard ;
- `static/template.css` contient le style, les couleurs et la mise en page ;
- `requirements.txt` liste les dépendances Python ;
- `README.md` contient une documentation courte ;
- `guide_collegue.md` contient la procédure complète de mise en place.

## 7. Adresse API facultative

Les mesures brutes sont également disponibles au format JSON à cette adresse :

```text
http://127.0.0.1:5000/api/stats
```

Cette adresse est utile pour vérifier que le serveur répond correctement.

## 8. Si le dashboard ne fonctionne pas

Vérifier les points suivants :

```bash
source .venv/bin/activate
python monitor.py
```

Puis vérifier que :

- le terminal ne contient pas de message d’erreur ;
- l’adresse utilisée est bien `http://127.0.0.1:5000` ;
- le navigateur est ouvert dans la VM ;
- le dossier `templates` se trouve bien à côté de `monitor.py` ;
- le dossier `static` se trouve bien à côté de `monitor.py`.

Si le port 5000 est déjà utilisé, modifier temporairement la dernière ligne de `monitor.py` :

```python
app.run(host="127.0.0.1", port=5001, debug=False)
```

Puis ouvrir :

```text
http://127.0.0.1:5001
```

## Résultat attendu

Le navigateur affiche une page intitulée **Challenge Triple A** avec six sections : système, processeur, mémoire, réseau, processus et fichiers. Les valeurs sont celles de la VM Ubuntu sur laquelle le programme tourne.
