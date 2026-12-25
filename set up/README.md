# Configuration et démarrage

Ce dossier rassemble les notes opérationnelles du backend Qualitick : lancement local, configuration des services et des comptes, commandes utiles, OAuth Google et traductions. Il complète le code présent dans le dossier [backend/](../backend/) ; il ne contient pas l'application Django elle-même.

## Guides disponibles

- [Lancer le backend en local sous Windows/PowerShell](run_backend_on_local.txt) : environnement Python, `.env`, PostgreSQL, Redis, API Django, WebSockets et tests.
- [Valeurs des variables d’environnement par environnement](valeurs.env.txt) : explications détaillées pour local, développement, staging et production.
- [Commandes système et réseau](system/commands.txt)
- [Configuration générale et secrets Firebase](configurations/config.txt)
- [Configuration Google OAuth](configurations/GoogleOAuth.txt)
- [Notes de configuration — développement](configurations/to_do_dev.txt)
- [Notes de configuration — production](configurations/to_do_prod.txt)
- [Configuration des comptes — commune](Accounts/common.txt)
- [Configuration des comptes — développement](Accounts/dev.txt)
- [Configuration des comptes — production](Accounts/prod.txt)
- [Traductions](configurations/translation.txt)

Les fichiers de notes sont des indications de configuration; ils peuvent contenir des exemples ou des étapes à vérifier avant usage. Ne copiez pas de secrets réels dans le dépôt et ne commitez pas de clés privées Firebase.

## Documentation du dépôt

- [Vue d'ensemble du dépôt](../README.md)
- [Documentation du projet Django](../backend/README.md)
