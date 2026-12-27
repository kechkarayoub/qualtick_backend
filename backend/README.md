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

## Authentification sociale

Le backend valide les jetons Google, Facebook et Apple côté serveur avant d’utiliser
l’adresse e-mail comme identité du compte. Configurer `GOOGLE_SIGN_IN_WEB_CLIENT_ID`,
`FACEBOOK_APP_ID`/`FACEBOOK_APP_SECRET` et `APPLE_SIGN_IN_CLIENT_IDS` dans
l’environnement. Facebook envoie un access token sous `access_token`; Google et Apple
utilisent `id_token`. Pour Apple, les audiences autorisées sont séparées par des
virgules. Voir le [guide des variables d’environnement](../set%20up/valeurs.env.txt)
pour les détails de configuration.

## Documentation du dépôt

- [Vue d'ensemble du dépôt](../README.md)
- [Configuration et démarrage](../set%20up/README.md)
