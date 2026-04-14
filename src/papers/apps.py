from django.apps import AppConfig


class PapersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "src.papers"
    label = "papers"

    def ready(self) -> None:
        from src.core.mongo import connect_mongodb

        connect_mongodb()
