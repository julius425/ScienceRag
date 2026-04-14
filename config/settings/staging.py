from pathlib import Path

import environ

from .base import *  # noqa: F401, F403

env = environ.Env()
environ.Env.read_env(Path(__file__).resolve().parent.parent.parent / ".env.staging")

DEBUG = False

SECURE_HSTS_SECONDS = 3600
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
