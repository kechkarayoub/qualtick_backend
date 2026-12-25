"""Firebase configuration and initialization for the backend."""
import logging
from pathlib import Path

import firebase_admin
from firebase_admin import credentials

from django.conf import settings

logger = logging.getLogger(__name__)

# Initialize Firebase Admin SDK

# Check if Firebase is already initialized (prevents duplicate initialization errors)
if not firebase_admin._apps: # pylint: disable=protected-access
    credential_path = Path(settings.FIREBASE_CREDENTIALS_PATH)
    if credential_path.is_file():
        cred = credentials.Certificate(str(credential_path))
        firebase_admin.initialize_app(cred)
    else:
        logger.warning(
            "Firebase Admin SDK not initialized: credential file not found at %s. "
            "Firebase-dependent features will be unavailable.",
            credential_path,
        )
