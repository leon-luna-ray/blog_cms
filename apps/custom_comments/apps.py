from django.apps import AppConfig


class CustomCommentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.custom_comments"

    def ready(self):
        from . import receivers  # noqa: F401
