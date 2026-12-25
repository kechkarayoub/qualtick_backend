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
- les notifications push Firebase Cloud Messaging sur plusieurs appareils ;
- l’internationalisation en français, anglais et arabe.

La persistance principale est assurée par PostgreSQL, Redis prend en charge les couches de messages et le cache, et Docker Compose permet d’exécuter PostgreSQL, Redis, Django et le service WebSocket ensemble.

## Prompt de contexte pour les agents IA

```text
Travaille sur le projet Django « Qualitick Backend » situé dans ce dépôt.

Objectif de l’application :
- fournir une API REST sécurisée pour l’inscription, la connexion JWT, les profils, les permissions, la vérification des e-mails et téléphones, la réinitialisation des mots de passe et la connexion Google ;
- gérer les journaux d’audit, les messages de contact, l’internationalisation (arabe, anglais, français), les notifications WebSocket et les notifications Firebase Cloud Messaging ;
- utiliser PostgreSQL comme base principale, Redis pour Channels/cache et Docker Compose pour le déploiement.

Organisation importante :
- backend/accounts : utilisateurs, authentification, jetons, profils, vérifications et notifications d’appareil ;
- backend/backend : configuration Django, routes principales, vues, services, modèles communs, middleware et WebSockets ;
- backend/permissions : permissions et règles d’accès ;
- backend/i18n_switcher : internationalisation et changement de langue ;
- set up : procédures locales, comptes, configuration et commandes ;
- backend/manage.py : point d’entrée des commandes Django ;
- backend/requirements.txt : dépendances Python ;
- backend/docker-compose.yml : services PostgreSQL, Redis, Django/Daphne.

Règles avant toute modification :
1. Lire les fichiers concernés et les tests associés avant de modifier.
2. Préserver les paramètres multi-base : utiliser db_alias/get_db_alias pour les opérations sur les utilisateurs et les données.
3. Ne jamais rendre modifiables depuis une API publique les champs de vérification, les statuts internes, les jetons de vérification ou les droits administratifs.
4. Utiliser les validateurs Django pour les mots de passe et la blacklist pour révoquer les sessions lors d’un changement ou d’une réinitialisation.
5. Ne jamais écrire ou commiter de secrets, clés Firebase, fichiers .env ou credentials réels.
6. Éviter les changements incompatibles avec Django 5.1, Django REST Framework, Channels et SimpleJWT.
7. Corriger les erreurs avec des changements minimaux, ajouter ou mettre à jour les tests et vérifier python manage.py check.
8. Exécuter compileall et les tests pertinents ; si les services Docker/PostgreSQL ne sont pas disponibles, indiquer clairement cette limitation.
9. Pour chaque nouvelle fonctionnalité implémentée, mettre à jour immédiatement tous les README concernés — au minimum README.md à la racine, backend/README.md si le backend est affecté, et set up/README.md si la configuration ou le démarrage change — ainsi que la section « Prompt de contexte pour les agents IA » de README.md afin que le prompt reste fidèle aux fonctionnalités actuelles.
```
