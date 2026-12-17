"""Минимальные настройки для демонстрации загрузки SECRET_KEY."""
import os

from django.core.exceptions import ImproperlyConfigured


def required(name):
    value = os.getenv(name)
    if not value:
        raise ImproperlyConfigured(f"Не задана переменная {name}. Проверьте .env в корне проекта.")
    return value


if os.getenv("DJANGO_USE_VAULT") == "1":
    from .vault import read_secret_key

    SECRET_KEY = read_secret_key(required("VAULT_ADDR"), required("VAULT_TOKEN_FILE"))
else:
    SECRET_KEY = required("DJANGO_SECRET_KEY")
