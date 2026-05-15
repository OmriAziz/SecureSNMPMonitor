# SecureSNMPMonitor - Rapport de Projet & Documentation

SecureSNMPMonitor est une application logicielle professionnelle de supervision et d'administration réseau développée en Python. Ce projet a été conçu pour interroger, analyser et afficher les métriques en temps réel d'équipements réseau (tels que des routeurs ou commutateurs Cisco) via le protocole SNMP, tout en appliquant de stricts principes de cybersécurité.

---

## 1. Architecture Logicielle

Le projet est construit sur une architecture modulaire et orientée objet, s'inspirant du modèle **MVC (Modèle-Vue-Contrôleur)** pour séparer clairement l'interface graphique de la logique métier et de la gestion des données.

- **`gui/` (Vue)** : Utilise `CustomTkinter` pour offrir une interface moderne (Dark Mode). Ce module gère les tableaux de bord dynamiques, les formulaires d'ajout (avec support dynamique v2c/v3) et les graphiques en temps réel via `matplotlib`.
- **`database/` (Modèle)** : Encapsule toutes les requêtes SQL (SQLite3) via le fichier `db_manager.py`. Les opérations CRUD sont isolées, prévenant ainsi les injections SQL grâce à l'utilisation systématique de requêtes paramétrées.
- **`monitoring/` & `snmp/` (Contrôleur & Services)** : 
  - `monitor_engine.py` agit comme le cerveau. Il déploie un *thread* (processus léger en arrière-plan) indépendant pour chaque équipement afin d'éviter tout ralentissement de l'interface graphique.
  - `snmp_manager.py` s'interface avec la bibliothèque `pysnmp` (version 7.x, asynchrone) pour extraire l'Uptime, le processeur et la mémoire de manière standardisée.

---

## 2. Stockage des Données (Base de données locale)

Le stockage repose sur **SQLite3**, choisi pour sa légèreté, sa rapidité et son fonctionnement sans serveur, ce qui rend l'application facilement portable. Le schéma de la base (`monitor.db`) est initialisé automatiquement au lancement par `init_db.py` :

1. **Table `devices`** : Stocke l'inventaire des routeurs/switchs (IP, hostname, version SNMP, statut actuel). Les mots de passe et communautés SNMP y sont stockés de manière **chiffrée**.
2. **Table `history`** : Fonctionne comme un puits de métriques (Time-Series). Elle enregistre régulièrement l'usage CPU, la RAM et l'Uptime. C'est cette table qui permet aux graphiques Matplotlib de tracer l'évolution temporelle.
3. **Table `alerts`** : Archive les comportements anormaux détectés (Timeout d'un routeur, ou CPU > 80%).
4. **Table `users`** : Stocke les accès administrateurs permettant de se connecter à l'interface. Les mots de passe ne sont jamais stockés en clair, mais hashés.

---

## 3. Mesures de Sécurité & Cybersécurité

La sécurité est un pilier fondamental de SecureSNMPMonitor, appliquée à trois niveaux distincts :

### A. Sécurité au repos (Data at Rest)
Il est critique de ne jamais stocker les clés d'accès réseau en texte brut. Le module `security/encryption.py` utilise la bibliothèque `cryptography` (module **Fernet**).
- Lors du premier lancement, une clé cryptographique symétrique (AES-128 en mode CBC) `security.key` est générée localement.
- Chaque *Community String* SNMPv2c ou mot de passe SNMPv3 saisi dans l'interface est **chiffré** avant d'être inséré dans la base SQLite.
- Lors de l'interrogation SNMP en arrière-plan, l'application les déchiffre à la volée en mémoire vive (RAM) uniquement.

### B. Sécurité des accès (Authentication)
- La table `users` contient les comptes administrateurs.
- Le mot de passe de connexion (ex: `admin`) est haché via **SHA-256**. L'application ne connaît pas le mot de passe, elle vérifie seulement si l'empreinte cryptographique correspond.

### C. Sécurité réseau (Data in Transit)
- Support complet de **SNMPv3** avec le modèle de sécurité USM (User-Based Security Model).
- L'application permet de configurer l'authentification réseau par hachage (**HMAC-SHA**) et le chiffrement de la charge utile SNMP via **AES-128**. Ainsi, les données réseau ne peuvent pas être lues lors d'une attaque par interception (Man-in-the-Middle).

---

## 4. Multithreading & Asynchronisme

L'un des défis techniques de ce projet était de concilier une interface graphique synchrone (`tkinter`) avec des requêtes réseau asynchrones de timeout variable.
- Chaque équipement réseau possède son propre `threading.Thread`.
- À l'intérieur de ce thread, une boucle d'événements asynchrone (`asyncio.new_event_loop()`) est créée de façon isolée pour héberger le moteur de **PySNMP 7.x**.
- Cela garantit qu'une coupure réseau sur un routeur (provoquant un timeout de 2 secondes) n'impactera ni l'interface graphique, ni la supervision des autres routeurs.

---

## 5. Fonctionnalités Avancées

- **Système d'Alertes Automatiques** : Le module `alerts_manager.py` analyse à chaque itération les données remontées. Si un processeur dépasse un seuil critique ou qu'un équipement ne répond plus au `ping`, une entrée de criticité "WARNING" ou "CRITICAL" est consignée.
- **Générateur d'Audit PDF** : Un module `reports/pdf_generator.py` exploitant `ReportLab` permet de compiler instantanément l'inventaire complet du réseau et les dernières alertes en un document de présentation professionnel PDF, généré dans le dossier `/reports/exports`.
- **Scan de Réseau** : Le composant `device_scanner.py` permet à l'administrateur de lancer une découverte sur un sous-réseau (CIDR) et d'ajouter automatiquement les hôtes vivants à la base de données.

---

## Instructions d'Installation et Lancement

1. **Prérequis** : Assurez-vous d'avoir Python 3.9+ installé.
2. Installez les dépendances via le terminal :
   ```bash
   pip install -r requirements.txt
   ```
3. Exécutez l'application :
   ```bash
   python main.py
   ```
4. Authentifiez-vous :
   - **Nom d'utilisateur** : `admin`
   - **Mot de passe** : `admin`

(La base de données `monitor.db` et la clé de chiffrement `security.key` se créeront automatiquement dans le dossier du projet).
