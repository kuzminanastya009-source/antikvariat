"""Поиск по русскому тексту без учёта регистра в SQLite.

Встроенный LIKE в SQLite не различает регистр только у латинских букв,
поэтому запрос «ваза» не находил бы «Ваза фарфоровая». Здесь LIKE
заменяется функцией на Python, которая сравнивает и русские буквы.
"""

import re


def like(pattern, value, escape=None):
    """Аналог LIKE: % — любой текст, _ — один символ."""
    if pattern is None or value is None:
        return None
    regex = ""
    symbols = iter(str(pattern))
    for symbol in symbols:
        if symbol == escape:
            regex += re.escape(next(symbols, ""))
        elif symbol == "%":
            regex += ".*"
        elif symbol == "_":
            regex += "."
        else:
            regex += re.escape(symbol)
    flags = re.IGNORECASE | re.DOTALL
    return re.fullmatch(regex, str(value), flags) is not None


def register_like(connection, **_kwargs):
    """Подключить функцию к новому соединению с SQLite."""
    if connection.vendor == "sqlite":
        connection.connection.create_function("like", 2, like)
        connection.connection.create_function("like", 3, like)
