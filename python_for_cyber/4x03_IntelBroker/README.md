# IntelBroker - Collecteur de renseignements sur une cible

## Description

**IntelBroker** est un outil de collecte et de centralisation de renseignements en cybersécurité (*Cyber Threat Intelligence*), développé en Python dans le cadre du programme de cybersécurité de la Holberton School.

Son objectif est de réaliser une analyse globale d'une adresse IP cible en combinant plusieurs sources de renseignements et un scan réseau. Le programme interroge différentes plateformes spécialisées afin de récupérer des informations sur la réputation, l'activité malveillante et l'exposition de la cible sur Internet.

IntelBroker s'appuie notamment sur **VirusTotal**, **AbuseIPDB** et **Shodan**, ainsi que sur **Nmap** pour identifier certains ports ouverts sur la machine analysée.

L'ensemble des opérations est orchestré de manière asynchrone grâce à `asyncio` et `aiohttp`. Les résultats sont ensuite regroupés dans un dossier de renseignements (*Target Dossier*) et exportés dans un rapport structuré au format JSON.

Ce projet permet ainsi de comprendre comment automatiser un processus de reconnaissance et de collecte de renseignements à partir de plusieurs sources complémentaires.

## Fonctionnalités

- **Collecte VirusTotal** : Interroge VirusTotal afin de récupérer des informations relatives à la réputation de l'adresse IP et à sa présence dans les bases de données de sécurité.
- **Analyse AbuseIPDB** : Recherche les signalements associés à l'adresse IP afin d'identifier d'éventuelles activités suspectes ou malveillantes.
- **Collecte Shodan** : Récupère des renseignements sur les services et les informations réseau associés à la cible.
- **Scan réseau avec Nmap** : Effectue un scan ciblé des ports TCP `22` et `80` afin d'identifier les services accessibles.
- **Exécution asynchrone** : Utilise `asyncio.gather()` pour lancer simultanément les différentes opérations de collecte et de scan.
- **Limitation de concurrence** : Utilise un sémaphore `asyncio.Semaphore` pour contrôler le nombre de tâches exécutées simultanément.
- **Gestion des erreurs** : Prend en compte les erreurs de connexion, les délais d'attente et les réponses HTTP indisponibles.
- **Mise en cache** : Prévoit un mécanisme de stockage local des réponses API dans un fichier JSON, avec une durée de validité configurée à une heure.
- **Centralisation des résultats** : Regroupe les informations collectées dans une structure `TargetDossier`.
- **Exportation JSON** : Génère un rapport contenant l'adresse IP cible, la date de collecte et les résultats de chaque source.
- **Mode verbose** : Permet d'afficher les différentes étapes de progression de l'analyse.

## Structure du projet

```text
4x03_IntelBroker/
│
├── intel_broker.py  # Programme principal et orchestration des analyses
├── api_client.py    # Communication avec les services de renseignement
├── scanner.py       # Exécution et analyse des résultats Nmap
├── models.py        # Modèle de données TargetDossier
├── cache.json       # Stockage local des résultats API (généré)
├── report.json      # Rapport JSON généré (exemple)
└── README.md        # Documentation du projet
```

## Technologies utilisées

- **Python 3** : Langage principal du projet.
- **Asyncio** : Gestion de l'exécution asynchrone des différentes opérations.
- **Aiohttp** : Réalisation des requêtes HTTP asynchrones.
- **Nmap** : Identification des ports ouverts sur la cible.
- **XML ElementTree** : Analyse des résultats XML générés par Nmap.
- **JSON** : Stockage des données en cache et génération des rapports.
- **Argparse** : Gestion des arguments transmis en ligne de commande.
- **Datetime** : Gestion des horodatages des rapports et des données collectées.

## Installation

Clonez le dépôt GitHub :

```bash
git clone https://github.com/Juleslgc/holbertonschool-cybersecurity.git
```

Accédez au répertoire du projet :

```bash
cd holbertonschool-cybersecurity/python_for_cyber/4x03_IntelBroker
```

Installez la dépendance Python nécessaire :

```bash
pip install -r requierement.txt
```

Vérifiez que Nmap est installé sur votre système :

```bash
nmap --version
```

Si nécessaire, installez-le sous Debian ou Kali Linux :

```bash
sudo apt install nmap
```

Le projet nécessite également qu'un service API local soit disponible sur le port `5000`. Ce service doit exposer les trois endpoints utilisés par le programme :

- `/virustotal/<IP>`
- `/abuseipdb/<IP>`
- `/shodan/<IP>`

Les accès aux services de renseignement doivent être configurés au niveau de ce service API.

## Utilisation

Le programme s'exécute depuis le terminal en fournissant une adresse IP cible ainsi qu'un fichier de sortie obligatoire.

```bash
python3 intel_broker.py 192.168.1.10 -o report.json
```

L'analyse interroge les trois sources de renseignement et lance parallèlement un scan Nmap sur les ports configurés.

### Arguments en ligne de commande

| Argument | Description | Obligatoire |
|---|---|---|
| `ip` | Adresse IP de la cible à analyser | Oui |
| `-o`, `--output` | Chemin du fichier JSON dans lequel enregistrer le rapport | Oui |
| `-v`, `--verbose` | Affiche les différentes étapes de progression de l'analyse | Non |

### Exemples

**Lancer une analyse classique :**

```bash
python3 intel_broker.py 192.168.1.10 -o report.json
```

**Lancer une analyse avec affichage détaillé :**

```bash
python3 intel_broker.py 192.168.1.10 -o report.json -v
```

**Utiliser une adresse IP publique :**

```bash
python3 intel_broker.py 8.8.8.8 -o google_report.json
```

L'utilisation d'une adresse IP publique doit respecter les conditions d'utilisation des services interrogés et les règles applicables aux opérations de reconnaissance réseau.

## Mise en œuvre technique

### 1. Orchestration asynchrone

Le fichier `intel_broker.py` constitue le point d'entrée principal du programme.

La fonction `gather_intel()` centralise les différentes opérations et utilise `asyncio.gather()` pour exécuter simultanément les requêtes vers VirusTotal, AbuseIPDB et Shodan, ainsi que le scan Nmap.

Cette approche permet de ne pas attendre la fin d'une opération avant de démarrer la suivante et améliore ainsi le temps global de collecte.

Un sémaphore configuré avec `asyncio.Semaphore(5)` permet également de limiter le nombre de tâches simultanées.

### 2. Communication avec les API

Le fichier `api_client.py` regroupe les fonctions responsables de la communication avec les services de renseignement.

Chaque service dispose de sa propre fonction :

- `query_virustotal()` : interroge l'endpoint VirusTotal.
- `query_abuseipdb()` : interroge l'endpoint AbuseIPDB.
- `query_shodan()` : interroge l'endpoint Shodan.

Ces fonctions utilisent `fetch_api()` pour mutualiser la gestion des requêtes HTTP.

La communication repose sur `aiohttp.ClientSession`, qui permet d'effectuer des requêtes HTTP de manière asynchrone.

Un délai d'attente de cinq secondes est configuré pour éviter qu'une requête ne bloque indéfiniment l'exécution du programme.

### 3. Gestion du cache

Le module `api_client.py` prévoit un système de cache local reposant sur le fichier `cache.json`.

Les réponses des services interrogés sont enregistrées avec un horodatage afin de pouvoir être réutilisées lors d'une prochaine analyse.

La durée de validité prévue est de 3600 secondes, soit une heure.

Ce mécanisme a pour objectif de limiter les requêtes répétitives, de réduire les temps de collecte et d'éviter de solliciter inutilement les services externes.

### 4. Scan réseau avec Nmap

Le fichier `scanner.py` est responsable de l'analyse réseau.

La fonction `run_nmap()` lance un processus Nmap de manière asynchrone à l'aide de `asyncio.create_subprocess_exec()`.

Le scan porte actuellement sur les ports TCP suivants :

- `22` : généralement associé au service SSH.
- `80` : généralement associé au service HTTP.

Les résultats sont exportés au format XML grâce à l'option `-oX`.

La fonction `parse_nmap_xml()` utilise ensuite `xml.etree.ElementTree` pour parcourir les résultats et identifier les ports dont l'état est `open`.

Seuls les ports ouverts sont conservés dans la liste finale.

### 5. Centralisation des informations

Le fichier `models.py` définit la classe `TargetDossier`.

Cette classe représente le dossier de renseignements associé à une cible et centralise les informations collectées :

- L'adresse IP analysée.
- Les données provenant de VirusTotal.
- Les données provenant d'AbuseIPDB.
- Les données provenant de Shodan.
- La liste des ports ouverts détectés par Nmap.

Cette organisation permet de séparer la collecte des informations de leur représentation et facilite leur exploitation dans le programme principal.

### 6. Génération du rapport JSON

Une fois les opérations terminées, `intel_broker.py` rassemble les informations dans un objet JSON.

Le rapport contient trois éléments principaux :

- `target` : l'adresse IP de la cible.
- `timestamp` : la date et l'heure de génération du rapport au format ISO 8601, en UTC.
- `intelligence` : les résultats obtenus auprès des différentes sources.

Le fichier est généré avec une indentation de quatre espaces afin de faciliter sa lecture et son exploitation par d'autres outils.

## Exemple de rapport généré

```json
{
    "target": "192.168.1.10",
    "timestamp": "2026-12-11T10:00:00+00:00",
    "intelligence": {
        "virustotal": {},
        "abuseipdb": {},
        "shodan": {},
        "nmap": [
            22,
            80
        ]
    }
}
```

Les données présentées dans cet exemple sont illustratives. Les résultats réels dépendent des réponses fournies par les services interrogés et du scan effectué.

## Objectifs pédagogiques

Ce projet permet de développer des compétences pratiques dans plusieurs domaines de la cybersécurité et de la programmation Python :

- Compréhension des principes de la Cyber Threat Intelligence (CTI).
- Collecte et corrélation de renseignements provenant de plusieurs sources.
- Utilisation de services de réputation IP tels que VirusTotal et AbuseIPDB.
- Exploitation de Shodan pour obtenir des informations sur les services exposés.
- Automatisation de scans réseau avec Nmap.
- Programmation asynchrone avec `asyncio`.
- Gestion des requêtes HTTP avec `aiohttp`.
- Utilisation des sémaphores pour contrôler la concurrence.
- Manipulation et analyse de données XML.
- Structuration et sérialisation des données JSON.
- Gestion des erreurs et des délais d'attente.
- Conception d'une architecture modulaire en Python.

## Avertissement de sécurité

IntelBroker est un projet pédagogique destiné à l'apprentissage de la collecte de renseignements en cybersécurité et à l'analyse d'exposition réseau.

Les analyses doivent être réalisées uniquement sur des systèmes dont vous êtes propriétaire ou pour lesquels vous disposez d'une autorisation explicite.

L'utilisation de VirusTotal, AbuseIPDB et Shodan doit respecter leurs conditions d'utilisation respectives.

Les informations collectées constituent des indicateurs de sécurité et ne doivent pas être considérées comme une preuve définitive de compromission ou de vulnérabilité.

## Auteur

Projet réalisé dans le cadre du cursus **Cybersecurity de la Holberton School**.