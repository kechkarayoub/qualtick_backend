# Qualitick Backend

Ce dossier est la racine du dépôt du backend Qualitick. Il regroupe le projet Django, ses applications et fichiers de déploiement, ainsi que les notes utilisées pour configurer et lancer le service. Le backend expose des fonctionnalités d'API et s'appuie notamment sur Django REST Framework, PostgreSQL, Channels et Firebase.

## Contenu principal

- [backend/](backend/) : code du projet Django, applications, configuration, routes HTTP et WebSocket.
- [set up/](set%20up/) : guides et notes de configuration, commandes et démarrage local.
- [backend/requirements.txt](backend/requirements.txt) : dépendances Python.
- [backend/Dockerfile](backend/Dockerfile) et [backend/docker-compose.yml](backend/docker-compose.yml) : configuration de conteneurisation.
- [backend/.env.example](backend/.env.example) : exemple de variables d'environnement, à utiliser comme modèle sans y placer de secrets réels.

Ne publiez jamais de clés privées, de fichier de compte de service Firebase ou de secrets d'environnement dans le dépôt.

## Documentation du dépôt

- [Documentation du code et du projet Django](backend/README.md)
- [Documentation de configuration et de démarrage](set%20up/README.md)

## À quoi sert cette application

Qualitick Backend est une API Django REST qui prend en charge l’application Qualitick. Elle gère notamment :

- l’inscription, la connexion, le renouvellement et la révocation des jetons JWT ;
- les profils utilisateurs, les préférences linguistiques, les thèmes, les fuseaux horaires et les médias de profil ;
- la vérification des adresses e-mail et des numéros de téléphone ;
- la connexion via Google et les flux de réinitialisation de mot de passe ;
- les permissions et rôles, les journaux d’audit et les messages de contact ;
- les notifications temps réel via Django Channels/WebSockets ;
- la diffusion des modifications de profil et de paramètres vers les autres appareils connectés; les changements/réinitialisations de mot de passe révoquent les jetons existants et notifient les sessions pour leur déconnexion ;
- les notifications push Firebase Cloud Messaging sur plusieurs appareils ;
- l’internationalisation en français, anglais et arabe.

La persistance principale est assurée par PostgreSQL, Redis prend en charge les couches de messages et le cache, et Docker Compose permet d’exécuter PostgreSQL, Redis, Django et le service WebSocket ensemble.

## Contexte pour Copilot

Le fichier [copilot.md](copilot.md) décrit le backend, son architecture, ses conventions et les consignes de validation. Il sert de contexte de référence pour Copilot et les autres agents IA avant toute modification du projet.
