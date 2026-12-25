"""
Django settings module initialization.
Automatically loads the appropriate settings based on the environment.
"""

from decouple import config

# Import base settings
from .base import *

# Load environment-specific settings
PIPLINE = get_secret("PIPLINE", "dev").lower()
IS_LOCAL_ENVIRONMENT = get_secret("IS_LOCAL_ENVIRONMENT", "false").lower() == "true"

if PIPLINE == "prd":
    from .production import *
elif PIPLINE == "stg":
    from .preproduction import *
elif PIPLINE == "dev":
    from .development import *

if IS_LOCAL_ENVIRONMENT:
    # Default to development settings
    from .local import *
    # Adjust logging for development
    if not TEST:
        LOGGING['handlers']['file']['level'] = 'INFO'
        LOGGING['loggers']['django']['handlers'] = ['console', 'file']
        LOGGING['loggers']['backend']['handlers'] = ['console', 'file']
