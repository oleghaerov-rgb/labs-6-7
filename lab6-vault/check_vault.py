"""Проверка интеграции с реальным Vault без вывода секретов."""
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import django
from django.conf import settings
from django.core import signing

from config.vault import read_secret_key


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()
    address = os.environ["VAULT_ADDR"]
    token_file = os.environ["VAULT_TOKEN_FILE"]
    if "DJANGO_SECRET_KEY" in os.environ:
        raise RuntimeError("В окружении приложения обнаружен DJANGO_SECRET_KEY")
    if settings.SECRET_KEY != read_secret_key(address, token_file):
        raise RuntimeError("Ключ в настройках не совпадает с ключом Vault")
    print("Ключ Django получен из Vault. В окружении приложения его нет.")

    payload = {"ticket": 101}
    signed = signing.dumps(payload)
    if signing.loads(signed) != payload:
        raise RuntimeError("Ошибка проверки подписи")
    print("Django подписал данные и проверил подпись.")

    token = Path(token_file).read_text(encoding="utf-8").strip()
    request = Request(address + "/v1/secret/data/other", headers={"X-Vault-Token": token})
    try:
        with urlopen(request, timeout=5):
            raise RuntimeError("Неожиданный доступ к другому пути")
    except HTTPError as error:
        if error.code != 403:
            raise
        print("Другой путь закрыт. Vault вернул HTTP 403.")


if __name__ == "__main__":
    main()
