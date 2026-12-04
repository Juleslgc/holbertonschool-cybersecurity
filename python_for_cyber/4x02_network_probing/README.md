# NetProbe - Scanner réseau

## Description

**NetProbe** est un outil de reconnaissance réseau développé en Python dans le cadre du programme de cybersécurité de la Holberton School.

Il permet aux utilisateurs d'effectuer des scans de ports TCP sur une machine cible, d'identifier les services accessibles et de récupérer des informations sur ces services grâce à la technique du *banner grabbing* (capture de bannière).

Le programme propose également plusieurs options pour personnaliser les scans, notamment la définition de plages de ports, l'ajout de délais entre les tentatives, le scan des ports dans un ordre aléatoire et la sélection d'une interface réseau source.

## Fonctionnalités

- **Scan de ports TCP** : Vérifie l'état des ports TCP sur une machine cible.
- **Multithreading** : Utilise `ThreadPoolExecutor` pour effectuer plusieurs connexions simultanément.
- **Ping Sweep** : Analyse un sous-réseau `/24` pour identifier les adresses IP acceptant des connexions TCP sur le port 80.
- **Banner Grabbing** : Récupère les informations (bannières) des services accessibles.
- **Reverse DNS** : Effectue des résolutions DNS inverses pour identifier le nom d'hôte associé à une adresse IP.
- **Détection de vulnérabilités** : Repère des signatures de versions spécifiques pour des services potentiellement vulnérables.
- **Scan UDP** : Inclut une fonctionnalité pour tester les ports UDP.
- **Exportation JSON** : Exporte les résultats vers un fichier au format JSON.
- **Personnalisation des scans** : Permet de définir des délais, de randomiser l'ordre des ports et de spécifier une adresse IP source. ## Structure du projet

```text
4x02_network_probing/
│
├── net_probe.py # Programme principal et arguments en ligne de commande
├── scanner.py # Fonctions de scan réseau
├── reporter.py # Génération de rapports au format JSON
├── utils.py # Utilitaires pour le scan
└── README.md
```

## Technologies

- Python 3
- Programmation par sockets
- Réseautage TCP/IP
- UDP
- Multithreading (`concurrent.futures`)
- Analyse d'arguments (`argparse`)
- JSON

## Installation

Clonez le dépôt :

```bash
git clone https://github.com/Juleslgc/holbertonschool-cybersecurity.git
```

Accédez au répertoire du projet :

```bash
cd holbertonschool-cybersecurity/python_for_cyber/4x02_network_probing
```

Aucune dépendance externe n'est requise ; le projet utilise uniquement des modules de la bibliothèque standard de Python.

## Utilisation

Exécutez le scanner en spécifiant une adresse IP cible :

```bash
python3 net_probe.py -t 192.168.1.10
```

Par défaut, le scanner vérifie les ports de `1` à `1000`.

### Arguments en ligne de commande

| Argument | Description | Valeur par défaut |
|---|---|---|
| `-t`, `--target` | Adresse IP cible (obligatoire) | Aucune |
| `-p`, `--ports` | Plage de ports à scanner | `1-1000` |
| `-o`, `--output` | Fichier de sortie au format JSON | Aucun |
| `-d`, `--delay` | Délai entre chaque tentative de scan (en secondes) | `0.0` |
| `-r`, `--random` | Scanner les ports dans un ordre aléatoire | Désactivé |
| `-i`, `--interface` | Adresse IP source locale | Aucune | ### Exemples

**Scanner une plage de ports spécifique :**

```bash
python3 net_probe.py -t 192.168.1.10 -p 1-1024
```

**Enregistrer les résultats du scan dans un fichier JSON :**

```bash
python3 net_probe.py -t 192.168.1.10 -o report.json
```

**Ajouter un délai entre les tentatives de scan :**

```bash
python3 net_probe.py -t 192.168.1.10 -d 0.5
```

**Scanner les ports dans un ordre aléatoire :**

```bash
python3 net_probe.py -t 192.168.1.10 -r
```

**Spécifier une adresse IP d'interface réseau source :**

```bash
python3 net_probe.py -t 192.168.1.10 -i 192.168.1.20
```

**Combinaison de plusieurs options :**

```bash
python3 net_probe.py -t 192.168.1.10 -p 1-1000 -d 0.2 -r -o report.json
```

## Mise en œuvre technique

### Connexions TCP

La fonction `check_port()` utilise le module `socket` de Python pour établir des connexions TCP.

Un délai d'attente (*timeout*) d'une seconde est configuré pour éviter que le scanner n'attende indéfiniment une réponse.

### Multithreading

La fonction `scan_ports()` utilise `ThreadPoolExecutor` avec un maximum de 50 threads (workers).

Cela permet de tester plusieurs ports simultanément, réduisant ainsi le temps nécessaire pour scanner une plage de ports.

### Récupération de bannière (*Banner Grabbing*)

La fonction `get_banner()` se connecte à un service accessible et tente de récupérer des informations sur le logiciel qui s'exécute derrière le port.

Pour les ports HTTP et HTTPS, elle envoie une requête HTTP et recherche l'en-tête `Server` dans la réponse. ### Détection de vulnérabilités

La fonction `check_vulnerability()` compare les bannières de service récupérées à une liste de signatures connues.

Il s'agit d'un mécanisme de détection élémentaire basé sur des signatures ; il ne saurait remplacer une évaluation complète des vulnérabilités.

### Génération de rapports au format JSON

Le module `reporter.py` utilise le module `json` de Python pour enregistrer les résultats de l'analyse dans un fichier JSON structuré.

## Objectifs pédagogiques

Ce projet permet d'acquérir une expérience pratique dans les domaines suivants :

- Programmation de sockets en Python.
- Communication TCP et UDP.
- Analyse de ports réseau.
- Multithreading et exécution concurrente.
- Gestion des délais d'attente (timeouts) et des exceptions.
- Récupération de bannières (banner grabbing).
- Résolutions DNS inverses (reverse DNS lookups).
- Identification élémentaire de services.
- Manipulation de fichiers JSON.
- Développement d'interfaces en ligne de commande.

## Avertissement de sécurité

NetProbe est destiné à des fins éducatives et à des tests de sécurité autorisés.