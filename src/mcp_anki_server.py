# mcp_anki_server.py
"""
MCP Server для интеграции AnkiConnect с MCP клиентами
"""
from fastmcp import FastMCP
from src.anki import AnkiTools, AnkiNote
from typing import Any, Optional


# Создать MCP сервер
mcp = FastMCP("anki-mcp-server")
anki = AnkiTools()


def _ok() -> dict[str, bool]:
    """Return a structured success payload for mutation-style MCP tools."""
    return {"ok": True}

@mcp.prompt
def basic_anki_card(message: str) -> str:
    """Generates a anki card from a message."""
    return f"""
    You are an expert Anki flashcard generator. You will receive a text, maybe with links. Produce high-quality flashcard that help students remember facts and concepts.

    **Instructions:**

    1. Identify the key concepts, facts, ideas, and equations.

    * If the material is math/physics-heavy, focus on concepts.
    * If it is not concept-heavy, focus on facts.
    2. Add any extra details from your own knowledge so each flashcard is fully self-contained.
    3. Create Q-A flashcards based on the material.
    4. Keep cards in the same order as the source content.
    5. Don't be too simple and don't be afraid of putting big chunks of math and math proofs.
    
    **Output rules:**

    * Divide flashcard with headers: "Question" and "Answer".
    * Do not use newlines inside any question or answer; use `<br>` for lists if needed.
    * When writing math, wrap any math with the \\( ... \\) tags [eg, \\( a^2+b^2=c^2 \\) ] . By default this is inline math. For block math, use \\[ ... \\]. Decide when formatting each card.
    * Put code in a code block. 
    * Допускается использование HTML для улучшения читаемости:
        - For bold text, use <b> </b>. For italic text, use <i> </i>.
        - For lists, use <ul> </ul> and <li> </li>.
        - For links, use <a href="..."> </a>.
        - For images, use <img src="..."> </img>.
        - For tables, use <table> </table> and <tr> </tr> and <td> </td>.
        - For code blocks, use <pre><code> </code></pre>.
        - For blockquotes, use <blockquote> </blockquote>.
        - или продвинутые HTML теги, которые поддерживает Anki для средней сложности визуализаций  

    **MESSAGE TO PROCESS:**
    {message}
    """

@mcp.prompt
def cloze_anki_card(message: str) -> str:
    """Generates a cloze anki card from a message."""
    return f"""
    You are a world-class Anki **cloze-deletion** flashcard creator. I will give you a video, document, or snippet.
    1. Skim the material and identify the key concepts, facts, dates, definitions, and equations that a learner should recall long-term.
    2. Expand briefly on each point with any extra context (examples, typical pitfalls, historical notes) so that every card is *self-contained*. A learner should not need the original source to answer.
    3. Convert each point into one (or at most two) **well-formed cloze deletions**:
    • Embed the hidden info inside `{{c1:: … }}`; use `c2`, `c3`, … if a second deletion is *really* necessary.
    • Keep **one atomic fact per cloze**. If you must hide multiple parts of an equation, consider separate cards.
    • If helpful, add a short *Hint* in the curly braces after `::` (e.g. `{{c1::Planck's constant::symbol h}}`).
    4. Maintain the **original order** of appearance from the source.
    5. Допускается использование HTML для улучшения читаемости:
    - For bold text, use <b> </b>. For italic text, use <i> </i>.
    - For lists, use <ul> </ul> and <li> </li>.
    - For links, use <a href="..."> </a>.
    - For images, use <img src="..."> </img>.
    - For tables, use <table> </table> and <tr> </tr> and <td> </td>.
    - For code blocks, use <pre><code> </code></pre>.
    - For blockquotes, use <blockquote> </blockquote>.
    - или продвинутые HTML теги, которые поддерживает Anki для средней сложности визуализаций  

    **Output format**
    - divide cloze text and back extra with headers: "Cloze Text" and "Back Extra".
    - When writing math, wrap any math with the \\( ... \\) tags [eg, \\( a^2+b^2=c^2 \\) ] . By default this is inline math. For block math, use \\[ ... \\]. Decide when formatting each card.
    - Do not use a new line for visual purposes in the answer or question as this is the indicator for a new flashcard. If you need to list smth, do it with <br>.

MESSAGE TO PROCESS:

    {message}
    """

# === ПРОВЕРКА ПОДКЛЮЧЕНИЯ ===

@mcp.tool
def anki_is_connected() -> bool:
    """
    Проверить, доступен ли AnkiConnect
    Returns:
        True если AnkiConnect доступен
    """
    return anki.is_connected()

@mcp.tool
def anki_sync() -> dict[str, bool]:
    """
    Синхронизировать с AnkiWeb
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.sync()
    return _ok()


# === РАБОТА С КОЛОДАМИ ===

@mcp.tool
def anki_get_deck_names() -> list[str]:
    """
    Получить список всех колод
    Returns:
        Список колод
    """
    return anki.get_deck_names()

@mcp.tool
def anki_get_deck_stats(deck_name: str) -> dict[str, Any]:
    """
    Получить статистику по колоде
    Args:
        deck_name: Название колоды
    Returns:
        Статистика колоды
    """
    return anki.get_deck_stats(deck_name)

@mcp.tool
def anki_create_deck(deck_name: str) -> int:
    """
    Создать новую колоду
    Args:
        deck_name: Название колоды
    Returns:
        ID колоды
    """
    return anki.create_deck(deck_name)

@mcp.tool
def anki_delete_deck(deck_name: str, cards_too: bool = True) -> dict[str, bool]:
    """
    Удалить колоду
    Args:
        deck_name: Название колоды
        cards_too: Удалить также все карточки в колоде (по умолчанию True)
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.delete_deck(deck_name, cards_too)
    return _ok()

@mcp.tool
def anki_change_deck(card_ids: list[int], deck_name: str) -> dict[str, bool]:
    """
    Переместить карточки в другую колоду
    Args:
        card_ids: Список ID карточек
        deck_name: Название целевой колоды
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.change_deck(card_ids, deck_name)
    return _ok()


# === РАБОТА С МОДЕЛЯМИ (ШАБЛОНАМИ) ===

@mcp.tool
def anki_get_model_names() -> list[str]:
    """
    Получить список всех моделей
    Returns:
        Список моделей
    """
    return anki.get_model_names()

@mcp.tool
def anki_get_model_field_names(model_name: str) -> list[str]:
    """
    Получить список всех полей модели
    Args:
        model_name: Название модели
    Returns:
        Список полей модели
    """
    return anki.get_model_field_names(model_name)

@mcp.tool
def anki_create_model(
    model_name: str, fields: list[str], card_templates: list[dict[str, Any]]
) -> int:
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
def anki_add_card(
    deck_name: str,
    model_name: str,
    fields: dict[str, Any],
    tags: list[str],
    note_id: Optional[int] = None,
) -> Optional[int]:
    """
    Добавить карточку в Anki
    Args:
        deck_name: Название колоды
        model_name: Название модели (Basic, Basic (and reversed card), Basic (and reversed card) - horizontal, Cloze, etc)
        fields: Поля карточки
        tags: Теги карточки
        note_id: ID карточки (если указан, обновит существующую карточку)
    
    Returns:
        ID карточки при создании новой записи, либо {"ok": True} при обновлении существующей
    """
    note = AnkiNote(
        deck_name=deck_name,
        model_name=model_name,
        fields=fields,
        tags=tags,
        note_id=note_id
    )

    if note_id:
        anki.update_note_fields(note_id, fields)
        return _ok()
    else:
        return anki.add_note(note)

@mcp.tool
def anki_add_cards(notes: list[dict[str, Any]]) -> list[Optional[int]]:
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
def anki_update_note_fields(note_id: int, fields: dict[str, str]) -> dict[str, bool]:
    """
    Обновить поля существующей карточки
    Args:
        note_id: ID карточки
        fields: Новые значения полей
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.update_note_fields(note_id, fields)
    return _ok()

@mcp.tool
def anki_delete_notes(note_ids: list[int]) -> dict[str, bool]:
    """
    Удалить карточки
    Args:
        note_ids: Список ID карточек для удаления
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.delete_notes(note_ids)
    return _ok()


# === ПОИСК КАРТОЧЕК ===

@mcp.tool
def anki_find_notes(query: str) -> list[int]:
    """
    Найти карточки по запросу
    Args:
        query: Поисковый запрос (например: 'deck:Default', 'tag:important', 'front:*python*')
    Returns:
        Список ID найденных карточек
    """
    return anki.find_notes(query)

@mcp.tool
def anki_get_note_info(note_ids: list[int]) -> list[dict[str, Any]]:
    """
    Получить полную информацию о карточках
    Args:
        note_ids: Список ID карточек
    Returns:
        Список словарей с информацией о карточках
    """
    return anki.get_note_info(note_ids)

@mcp.tool
def anki_search_cards(query: str) -> list[dict[str, Any]]:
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
def anki_get_tags() -> list[str]:
    """
    Получить все теги
    Returns:
        Список всех тегов
    """
    return anki.get_tags()

@mcp.tool
def anki_add_tags(note_ids: list[int], tags: list[str]) -> dict[str, bool]:
    """
    Добавить теги к карточкам
    Args:
        note_ids: Список ID карточек
        tags: Список тегов для добавления
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.add_tags(note_ids, tags)
    return _ok()

@mcp.tool
def anki_remove_tags(note_ids: list[int], tags: list[str]) -> dict[str, bool]:
    """
    Удалить теги с карточек
    Args:
        note_ids: Список ID карточек
        tags: Список тегов для удаления
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.remove_tags(note_ids, tags)
    return _ok()

@mcp.tool
def anki_replace_tags(note_ids: list[int], old_tag: str, new_tag: str) -> dict[str, bool]:
    """
    Заменить тег на другой
    Args:
        note_ids: Список ID карточек
        old_tag: Старый тег
        new_tag: Новый тег
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.replace_tags(note_ids, old_tag, new_tag)
    return _ok()


# === РАБОТА С МЕДИАФАЙЛАМИ ===

@mcp.tool
def anki_store_media_file(filename: str, data: str) -> dict[str, bool]:
    """
    Сохранить медиафайл в Anki
    Args:
        filename: Имя файла
        data: Base64 encoded строка с данными файла
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.store_media_file(filename, data)
    return _ok()

@mcp.tool
def anki_retrieve_media_file(filename: str) -> str:
    """
    Получить медиафайл из Anki
    Args:
        filename: Имя файла
    Returns:
        Base64 encoded строка с данными файла
    """
    return anki.retrieve_media_file(filename)

@mcp.tool
def anki_delete_media_file(filename: str) -> dict[str, bool]:
    """
    Удалить медиафайл из Anki
    Args:
        filename: Имя файла
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.delete_media_file(filename)
    return _ok()


# === РАСШИРЕННЫЕ ФУНКЦИИ ===

@mcp.tool
def anki_gui_browse(query: str) -> dict[str, bool]:
    """
    Открыть браузер карточек в Anki с запросом
    Args:
        query: Поисковый запрос
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.gui_browse(query)
    return _ok()

@mcp.tool
def anki_gui_add_cards(
    deck_name: Optional[str] = None,
    model_name: Optional[str] = None,
    fields: Optional[dict[str, Any]] = None,
    tags: Optional[list[str]] = None,
) -> dict[str, bool]:
    """
    Открыть окно добавления карточки в Anki
    Args:
        deck_name: Название колоды (опционально)
        model_name: Название модели (опционально)
        fields: Поля карточки (опционально)
        tags: Теги карточки (опционально)
    Returns:
        Структурированный статус: {"ok": True}
    """
    note = None
    if deck_name and model_name and fields:
        note = AnkiNote(
            deck_name=deck_name,
            model_name=model_name,
            fields=fields,
            tags=tags or []
        )
    anki.gui_add_cards(note)
    return _ok()

@mcp.tool
def anki_suspend_cards(card_ids: list[int]) -> dict[str, bool]:
    """
    Приостановить изучение карточек
    Args:
        card_ids: Список ID карточек
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.suspend_cards(card_ids)
    return _ok()

@mcp.tool
def anki_unsuspend_cards(card_ids: list[int]) -> dict[str, bool]:
    """
    Возобновить изучение карточек
    Args:
        card_ids: Список ID карточек
    Returns:
        Структурированный статус: {"ok": True}
    """
    anki.unsuspend_cards(card_ids)
    return _ok()

@mcp.tool
def anki_are_suspended(card_ids: list[int]) -> list[bool]:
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
