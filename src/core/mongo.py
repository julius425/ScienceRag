import mongoengine
from django.conf import settings


def connect_mongodb() -> None:
    mongoengine.connect(
        db=settings.MONGODB_DB,
        host=settings.MONGODB_URL,
        alias="default",
    )
