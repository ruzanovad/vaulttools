# mcp_anki_server.py
"""
MCP Server для интеграции AnkiConnect с MCP клиентами
"""
from fastmcp import FastMCP
from anki import AnkiTools, AnkiNote
import json
from typing import Any, Optional


# Создать MCP сервер
mcp = FastMCP("anki-mcp-server")
anki = AnkiTools()


# === ПРОВЕРКА ПОДКЛЮЧЕНИЯ ===

@mcp.tool
def anki_is_connected():
    """
    Проверить, доступен ли AnkiConnect
    Returns:
        True если AnkiConnect доступен
    """
    return anki.is_connected()

@mcp.tool
def anki_sync():
    """
    Синхронизировать с AnkiWeb
    Returns:
        Результат синхронизации
    """
    return anki.sync()


# === РАБОТА С КОЛОДАМИ ===

@mcp.tool
def anki_get_deck_names():
    """
    Получить список всех колод
    Returns:
        Список колод
    """
    return anki.get_deck_names()

@mcp.tool
def anki_get_deck_stats(deck_name: str):
    """
    Получить статистику по колоде
    Args:
        deck_name: Название колоды
    Returns:
        Статистика колоды
    """
    return anki.get_deck_stats(deck_name)

@mcp.tool
def anki_create_deck(deck_name: str):
    """
    Создать новую колоду
    Args:
        deck_name: Название колоды
    Returns:
        ID колоды
    """
    return anki.create_deck(deck_name)

@mcp.tool
def anki_delete_deck(deck_name: str, cards_too: bool = True):
    """
    Удалить колоду
    Args:
        deck_name: Название колоды
        cards_too: Удалить также все карточки в колоде (по умолчанию True)
    Returns:
        Результат удаления
    """
    return anki.delete_deck(deck_name, cards_too)

@mcp.tool
def anki_change_deck(card_ids: list[int], deck_name: str):
    """
    Переместить карточки в другую колоду
    Args:
        card_ids: Список ID карточек
        deck_name: Название целевой колоды
    Returns:
        Результат перемещения
    """
    return anki.change_deck(card_ids, deck_name)


# === РАБОТА С МОДЕЛЯМИ (ШАБЛОНАМИ) ===

@mcp.tool
def anki_get_model_names():
    """
    Получить список всех моделей
    Returns:
        Список моделей
    """
    return anki.get_model_names()

@mcp.tool
def anki_get_model_field_names(model_name: str):
    """
    Получить список всех полей модели
    Args:
        model_name: Название модели
    Returns:
        Список полей модели
    """
    return anki.get_model_field_names(model_name)

@mcp.tool
def anki_create_model(model_name: str, fields: list[str], card_templates: list[dict]):
    """
    Создать новую модель карточек (Basic, Basic (and reversed card), Basic (and reversed card) - horizontal, Cloze, etc)
    Args:
        model_name: Название модели
        fields: Поля модели
        card_templates: Шаблоны карточек
    Returns:
        ID модели
    """
    return anki.create_model(model_name, fields, card_templates)


# === СОЗДАНИЕ И ИЗМЕНЕНИЕ КАРТОЧЕК ===

@mcp.tool
def anki_add_card(deck_name: str, model_name: str, fields: dict[str, Any], tags: list[str], note_id: Optional[int] = None):
    """
    Добавить карточку в Anki
    Args:
        deck_name: Название колоды
        model_name: Название модели (Basic, Basic (and reversed card), Basic (and reversed card) - horizontal, Cloze, etc)
        fields: Поля карточки
        tags: Теги карточки
        note_id: ID карточки (если указан, обновит существующую карточку)
    
    Returns:
        ID карточки
    """
    note = AnkiNote(
        deck_name=deck_name,
        model_name=model_name,
        fields=fields,
        tags=tags,
        note_id=note_id
    )

    if note_id:
        return anki.update_note_fields(note_id, fields)
    else:
        return anki.add_note(note)

@mcp.tool
def anki_add_cards(notes: list[dict[str, Any]]):
    """
    Добавить несколько карточек пакетно
    Args:
        notes: Список словарей с полями: deck_name, model_name, fields, tags
    Returns:
        Список ID добавленных карточек
    """
    anki_notes = [
        AnkiNote(
            deck_name=note["deck_name"],
            model_name=note["model_name"],
            fields=note["fields"],
            tags=note.get("tags", [])
        )
        for note in notes
    ]
    return anki.add_notes(anki_notes)

@mcp.tool
def anki_update_note_fields(note_id: int, fields: dict[str, str]):
    """
    Обновить поля существующей карточки
    Args:
        note_id: ID карточки
        fields: Новые значения полей
    Returns:
        Результат обновления
    """
    return anki.update_note_fields(note_id, fields)

@mcp.tool
def anki_delete_notes(note_ids: list[int]):
    """
    Удалить карточки
    Args:
        note_ids: Список ID карточек для удаления
    Returns:
        Результат удаления
    """
    return anki.delete_notes(note_ids)


# === ПОИСК КАРТОЧЕК ===

@mcp.tool
def anki_find_notes(query: str):
    """
    Найти карточки по запросу
    Args:
        query: Поисковый запрос (например: 'deck:Default', 'tag:important', 'front:*python*')
    Returns:
        Список ID найденных карточек
    """
    return anki.find_notes(query)

@mcp.tool
def anki_get_note_info(note_ids: list[int]):
    """
    Получить полную информацию о карточках
    Args:
        note_ids: Список ID карточек
    Returns:
        Список словарей с информацией о карточках
    """
    return anki.get_note_info(note_ids)

@mcp.tool
def anki_search_cards(query: str):
    """
    Найти карточки в Anki и получить их информацию
    Args:
        query: Поисковый запрос
    Returns:
        Список карточек с полной информацией
    """
    return anki.find_and_get_notes(query)


# === РАБОТА С ТЕГАМИ ===

@mcp.tool
def anki_get_tags():
    """
    Получить все теги
    Returns:
        Список всех тегов
    """
    return anki.get_tags()

@mcp.tool
def anki_add_tags(note_ids: list[int], tags: list[str]):
    """
    Добавить теги к карточкам
    Args:
        note_ids: Список ID карточек
        tags: Список тегов для добавления
    Returns:
        Результат добавления тегов
    """
    return anki.add_tags(note_ids, tags)

@mcp.tool
def anki_remove_tags(note_ids: list[int], tags: list[str]):
    """
    Удалить теги с карточек
    Args:
        note_ids: Список ID карточек
        tags: Список тегов для удаления
    Returns:
        Результат удаления тегов
    """
    return anki.remove_tags(note_ids, tags)

@mcp.tool
def anki_replace_tags(note_ids: list[int], old_tag: str, new_tag: str):
    """
    Заменить тег на другой
    Args:
        note_ids: Список ID карточек
        old_tag: Старый тег
        new_tag: Новый тег
    Returns:
        Результат замены тегов
    """
    return anki.replace_tags(note_ids, old_tag, new_tag)


# === РАБОТА С МЕДИАФАЙЛАМИ ===

@mcp.tool
def anki_store_media_file(filename: str, data: str):
    """
    Сохранить медиафайл в Anki
    Args:
        filename: Имя файла
        data: Base64 encoded строка с данными файла
    Returns:
        Результат сохранения
    """
    return anki.store_media_file(filename, data)

@mcp.tool
def anki_retrieve_media_file(filename: str):
    """
    Получить медиафайл из Anki
    Args:
        filename: Имя файла
    Returns:
        Base64 encoded строка с данными файла
    """
    return anki.retrieve_media_file(filename)

@mcp.tool
def anki_delete_media_file(filename: str):
    """
    Удалить медиафайл из Anki
    Args:
        filename: Имя файла
    Returns:
        Результат удаления
    """
    return anki.delete_media_file(filename)


# === РАСШИРЕННЫЕ ФУНКЦИИ ===

@mcp.tool
def anki_gui_browse(query: str):
    """
    Открыть браузер карточек в Anki с запросом
    Args:
        query: Поисковый запрос
    Returns:
        Результат открытия браузера
    """
    return anki.gui_browse(query)

@mcp.tool
def anki_gui_add_cards(deck_name: Optional[str] = None, model_name: Optional[str] = None, fields: Optional[dict[str, Any]] = None, tags: Optional[list[str]] = None):
    """
    Открыть окно добавления карточки в Anki
    Args:
        deck_name: Название колоды (опционально)
        model_name: Название модели (опционально)
        fields: Поля карточки (опционально)
        tags: Теги карточки (опционально)
    Returns:
        Результат открытия окна
    """
    note = None
    if deck_name and model_name and fields:
        note = AnkiNote(
            deck_name=deck_name,
            model_name=model_name,
            fields=fields,
            tags=tags or []
        )
    return anki.gui_add_cards(note)

@mcp.tool
def anki_suspend_cards(card_ids: list[int]):
    """
    Приостановить изучение карточек
    Args:
        card_ids: Список ID карточек
    Returns:
        Результат приостановки
    """
    return anki.suspend_cards(card_ids)

@mcp.tool
def anki_unsuspend_cards(card_ids: list[int]):
    """
    Возобновить изучение карточек
    Args:
        card_ids: Список ID карточек
    Returns:
        Результат возобновления
    """
    return anki.unsuspend_cards(card_ids)

@mcp.tool
def anki_are_suspended(card_ids: list[int]):
    """
    Проверить, приостановлены ли карточки
    Args:
        card_ids: Список ID карточек
    Returns:
        Список булевых значений (True если карточка приостановлена)
    """
    return anki.are_suspended(card_ids)


# Запуск сервера
if __name__ == "__main__":
    mcp.run()