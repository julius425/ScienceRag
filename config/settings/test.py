from .base import *  # noqa: F401, F403

SECRET_KEY = "test-secret-key-not-for-production"  # noqa: S105

DEBUG = False

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "sciencerag_test",
        "USER": "sciencerag",
        "PASSWORD": "sciencerag",
        "HOST": "localhost",
        "PORT": "5432",
        "TEST": {"NAME": "sciencerag_test"},
    }
}

MONGODB_URL = "mongodb://localhost:27017/sciencerag_test"
MONGODB_DB = "sciencerag_test"

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

QDRANT_HOST = "localhost"
QDRANT_PORT = 6333
QDRANT_COLLECTION_NAME = "science_papers_test"

LLM_PROVIDER = "mock"
EMBEDDING_PROVIDER = "mock"

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
