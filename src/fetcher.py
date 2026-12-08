"""Загрузка метаданных пакета из официального npm registry."""

import json
import urllib.request
from urllib.error import HTTPError, URLError

REGISTRY_URL = "https://registry.npmjs.org"

class FetchError(RuntimeError):
    """Ошибка получения данных о пакете."""
    pass

def fetch_package_metadata(package_name: str, version: str = "latest") -> dict:
    """Скачивает и парсит метаданные конкретной версии пакета из npm registry."""
    url = f"{REGISTRY_URL}/{package_name}/{version}"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            raw = response.read()
            
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise FetchError(f"Некорректный JSON от {url}: {error}") from error
            
        if not isinstance(data, dict):
            raise FetchError(f"Ожидался JSON-объект в {url}.")
            
        return data

    except HTTPError as e:
        if e.code == 404:
            url_root = f"{REGISTRY_URL}/{package_name}"
            try:
                with urllib.request.urlopen(url_root, timeout=10) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    latest_ver = data.get("dist-tags", {}).get("latest")
                    if latest_ver:
                        return data.get("versions", {}).get(latest_ver, {})
                    raise FetchError(f"Не удалось найти версию для {package_name}")
            except Exception as e2:
                raise FetchError(f"Ошибка при получении данных: {e2}") from e2
        raise FetchError(f"HTTP ошибка {e.code} при запросе {url}") from e
    except URLError as e:
        raise FetchError(f"Сетевая ошибка при запросе {url}: {e.reason}") from e