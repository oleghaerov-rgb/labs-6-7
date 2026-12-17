"""Чтение ключа подписи Django из Vault KV v2 при старте."""
import json
from pathlib import Path
from urllib.request import Request, urlopen

from django.core.exceptions import ImproperlyConfigured


def read_secret_key(address, token_file):
    try:
        token = Path(token_file).read_text(encoding="utf-8").strip()
        request = Request(
            address.rstrip("/") + "/v1/secret/data/planner",
            headers={"X-Vault-Token": token},
        )
        with urlopen(request, timeout=5) as response:
            value = json.load(response)["data"]["data"]["django_secret_key"]
        if not isinstance(value, str) or not value.strip():
            raise ValueError
        return value
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise ImproperlyConfigured("Не удалось получить ключ Django из Vault.") from exc
