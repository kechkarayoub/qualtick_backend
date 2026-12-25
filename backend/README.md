# Projet Django Qualitick

Ce dossier contient l'application backend exécutable. C'est la racine Django : elle contient [manage.py](manage.py), les dépendances Python et les fichiers de conteneurisation, ainsi que les applications métier et le paquet de configuration Django.

## Organisation

- [accounts/](accounts/) : comptes utilisateurs, authentification, jetons et fonctionnalités associées.
- [backend/](backend/) : configuration du projet, routes, vues et services partagés, tâches administratives et support WebSocket.
- [permissions/](permissions/) : permissions et règles d'accès.
- [i18n_switcher/](i18n_switcher/) : gestion de la langue et de l'internationalisation.
- [templates/](templates/), [static/](static/) et [media_dev/](media_dev/) : ressources et fichiers associés à l'interface et aux médias.
- [requirements.txt](requirements.txt) : dépendances Python du service.
- [Dockerfile](Dockerfile) et [docker-compose.yml](docker-compose.yml) : exécution et services conteneurisés.

Pour lancer le serveur localement sous Windows, suivez le [guide étape par étape](../set%20up/run_backend_on_local.txt). Pour les autres notes de configuration, consultez le [guide de configuration](../set%20up/README.md). Les valeurs sensibles doivent être fournies par l'environnement et ne doivent pas être commitées.

## Documentation du dépôt

- [Vue d'ensemble du dépôt](../README.md)
- [Configuration et démarrage](../set%20up/README.md)
