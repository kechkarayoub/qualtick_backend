# Copilot Project Context — Qualitick Backend

## Project overview

Qualitick Backend is the Django backend for the Qualitick application. It provides REST APIs and WebSocket endpoints for user and account workflows, permissions, messaging, notifications, audit events, and localization.

## Main capabilities

- User registration and login with JWT access/refresh tokens, refresh rotation, logout, and session revocation.
- User profiles, profile images, language, theme, timezone, account status, permissions, and device registrations.
- Email and phone-number verification, password reset, and optional Google, Facebook,
  and Apple sign-in (provider tokens are verified server-side).
- Permission and role management, contact messages, and audit logging.
- Real-time notifications and profile/session updates using Django Channels and WebSockets.
- Profile and settings writes broadcast the complete user snapshot to connected clients; password changes/resets blacklist existing JWT sessions and broadcast logout events to other devices.
- Firebase integrations, including Firebase Authentication and Firebase Cloud Messaging push notifications.
- Internationalization for Arabic, English, and French.

## Technology and runtime

- Python 3.12 and Django 5.1.
- Django REST Framework and SimpleJWT for REST APIs and JWT authentication.
- Django Channels and Daphne for ASGI/WebSocket support.
- PostgreSQL for persistent data; Redis for Channels and caching.
- Firebase Admin SDK for Firebase features.
- Docker Compose can run PostgreSQL, Redis, and the backend services. Local Windows development may run Django/Daphne natively while PostgreSQL and Redis run locally or in Docker.

## Repository layout

- `backend/accounts/`: user model, serializers, authentication, account APIs, services, repositories, migrations, and tests.
- `backend/backend/`: Django project configuration, main URLs, shared views/services/models, middleware, health checks, and WebSocket routing/consumers.
- `backend/permissions/`: permission models, API, and access-control helpers.
- `backend/i18n_switcher/`: language selection, translation utilities, middleware, templates, and management tools.
- `backend/manage.py`: Django command entry point.
- `backend/backend/settings/`: shared, local-development, and production settings.
- `backend/requirements.txt`: pinned Python dependencies.
- `backend/docker-compose.yml`, `backend/Dockerfile`, and `backend/supervisord.conf`: container runtime configuration.
- `set up/`: setup notes and local running instructions. See `set up/run_backend_on_local.txt` and `set up/valeurs.env.txt`.
- Root `README.md` and `backend/README.md`: project documentation.

## Important implementation conventions

1. Before changing code, inspect the target code, its callers, related tests, settings, and migrations as appropriate.
2. Preserve support for database aliases/tenants. Use the existing repository/service patterns and `get_db_alias()` when reading or writing tenant-scoped data.
3. Never allow public API input to set verification flags, account/internal status, verification codes, admin privileges, or other trusted server-side state. Only trusted server-side flows should change them.
4. Use Django password validators when setting passwords. Revoke existing JWT sessions on password changes/resets where the existing workflow requires it.
5. Keep token rotation and the custom `parent_jti` relationship consistent with token blacklist behavior.
6. Never expose, print, commit, or copy real `.env` values, passwords, private keys, Firebase service-account JSON, or OAuth client secrets. Use `.env.example` for safe placeholders; local secrets belong only in ignored files or a secret manager.
7. Keep local, development, staging, and production configuration distinct. Do not enable permissive CORS, `DEBUG`, or debug toolbar in production.
8. Keep changes focused and backwards-compatible with the pinned dependencies unless the task explicitly asks for upgrades.
9. Add or update automated tests for changed behavior. Verify with `python manage.py check`, Python compilation, and relevant tests. Tests require PostgreSQL; WebSocket tests may require Redis. Clearly report unavailable services and unrun checks.
10. For every new feature, update all affected README files and setup documentation. Also update this `copilot.md` so future Copilot tasks receive accurate project context.

## Local development quick reference

Commands run from the `backend/` directory after activating its virtual environment:

- `python manage.py check`
- `python manage.py migrate`
- `python manage.py createsuperuser`
- `python manage.py runserver 127.0.0.1:8000` (or the port configured for local development)
- `daphne -b 127.0.0.1 -p 9000 backend.asgi:application`
- `python manage.py test`

Consult `set up/run_backend_on_local.txt` for environment setup, PostgreSQL/Redis ports, Docker-assisted local services, and troubleshooting. Never assume `.env` values or credentials; inspect only what is needed and do not repeat secrets in responses.
